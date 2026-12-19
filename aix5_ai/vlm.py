"""Describe persisted event images with one serial InternVL3 subprocess.

Pending work lives in SQLite so a burst of events or an application restart
cannot lose descriptions. The official local-image executable releases its
BPU allocation after each completed answer. The live detector never awaits it.
"""

from __future__ import annotations

import asyncio
from collections import deque
from dataclasses import dataclass
import logging
import json
import os
from pathlib import Path
import re
import shlex
import signal
import time

from .config import DEFAULT_LARGE_MODEL_SETTINGS

log = logging.getLogger("aix5.vlm")
_DEFAULT_MODEL_DIR = Path.home() / "aix5-ai" / "vision_models" / "internvl3-1b"
_DEFAULT_VIT = "vit_model_int16_VL3_1B_Instruct_X5.bin"
_DEFAULT_GGUF = "qwen2_5_q8_0_InternVL3_1B_Instruct.gguf"
_ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
_CJK = re.compile(r"[\u3400-\u9fff]")
_COMPLETE = re.compile(r"llama_perf_context_print:\s*total time\s*=")


def extract_title(output: str) -> str | None:
    """Accept answer text only after image inference and before performance logs.

    Requiring both markers prevents echoed prompts, startup parameters and
    incomplete output on timeout from becoming apparently successful titles.
    """
    text = _ANSI.sub("", output or "")
    if not _COMPLETE.search(text):
        return None
    start = text.rfind("Output from frame_id:")
    if start < 0:
        return None
    end = text.find("llama_perf_context_print:", start)
    lines = text[start:end].splitlines()[1:]
    for line in lines:
        value = line.strip()
        # llama.cpp logs are English; ROS diagnostics and echoed parameters
        # have a prefix. Only an unprefixed generated Chinese line is a title.
        if (not _CJK.search(value) or value.startswith("[")
                or re.match(r"^[\w./-]+\s*:", value, flags=re.ASCII)):
            continue
        value = re.sub(r"^(?:[-*•#]+\s*|(?:答案|标题)[:：]\s*)", "", value)
        value = re.sub(r"</s>|<\|[^>]+\|>", "", value)
        value = value.strip(' \t"\'“”「」*')
        value = re.split(r"[。！？!?]", value, maxsplit=1)[0].strip(" ，,：:;")
        value = re.sub(r"\s+", " ", value)
        if value:
            return value[:32]
    return None


@dataclass(frozen=True)
class VlmJob:
    event_id: str
    image_path: str
    camera_name: str = ""
    event_type: str = ""
    target_type: str = ""


class InternVL3EventWorker:
    def __init__(self, store, config=None):
        self.store = store
        model_dir = Path(os.getenv("AIX5_INTERNVL3_DIR", str(_DEFAULT_MODEL_DIR))).expanduser()
        self.run_dir = Path(os.getenv("AIX5_INTERNVL3_RUN_DIR", str(model_dir / "run"))).expanduser()
        self.vit_name = os.getenv("AIX5_INTERNVL3_VIT", _DEFAULT_VIT)
        self.gguf_name = os.getenv("AIX5_INTERNVL3_GGUF", _DEFAULT_GGUF)
        self.binary = os.getenv("AIX5_INTERNVL3_BIN", "/opt/tros/humble/lib/hobot_llamacpp/hobot_llamacpp")
        self.setup = os.getenv("AIX5_TROS_SETUP", "/opt/tros/humble/setup.bash")
        self.timeout = max(30, int(os.getenv("AIX5_INTERNVL3_TIMEOUT", "90")))
        self.threads = max(1, min(8, int(os.getenv("AIX5_INTERNVL3_THREADS", "4"))))
        self.config = {**DEFAULT_LARGE_MODEL_SETTINGS, **(config or {})}
        self.prompt = self.config["prompt"]
        self.min_interval_seconds = self.config["min_interval_seconds"]
        self.last_started_at = None
        self.task = None
        self.wake = asyncio.Event()
        self.active_event_id = None
        self.last_error = None
        self.last_duration_ms = None
        self.environment_enabled = os.getenv("AIX5_EVENT_VLM_ENABLED", "1").lower() not in {"0", "false", "off"}
        self.available = all(p.is_file() for p in (
                self.run_dir / self.vit_name, self.run_dir / self.gguf_name,
                Path(self.binary), Path(self.setup),
            ))
        self.enabled = self.config["enabled"] and self.available and self.environment_enabled

    async def start(self):
        log.info("InternVL3 事件描述 worker: %s", "enabled" if self.enabled else "disabled")
        self.last_started_at = await asyncio.to_thread(self.store.get, "vlm_last_started_at")
        if not self.enabled:
            await asyncio.to_thread(self.store.pause_event_ai_jobs)
        elif self.task is None or self.task.done():
            await asyncio.to_thread(self.store.recover_event_ai_jobs)
            self.task = asyncio.create_task(self._run(), name="aix5-internvl3-events")

    async def configure(self, config):
        self.config = dict(config)
        self.prompt = config["prompt"]
        self.min_interval_seconds = config["min_interval_seconds"]
        self.enabled = config["enabled"] and self.available and self.environment_enabled
        if not self.enabled:
            await self.stop()
            await asyncio.to_thread(self.store.pause_event_ai_jobs)
        elif self.task is None or self.task.done():
            await self.start()
        self.wake.set()

    async def stop(self):
        if self.task is not None:
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)
            self.task = None

    def enqueue(self, job: VlmJob) -> bool:
        # insert_event already saved ai_status=pending atomically with the
        # screenshot. This is only a wake-up hint; the DB is the queue.
        self.wake.set()
        return bool(self.enabled and self.task and not self.task.done())

    def snapshot(self):
        return {"enabled": self.enabled, "running": bool(self.task and not self.task.done()),
                "available": self.available, "environment_enabled": self.environment_enabled,
                "min_interval_seconds": self.min_interval_seconds,
                "last_started_at": self.last_started_at,
                "next_allowed_at": (self.last_started_at + self.min_interval_seconds) if self.last_started_at else None,
                "active_event_id": self.active_event_id, "last_error": self.last_error,
                "last_duration_ms": self.last_duration_ms}

    def _command(self, job: VlmJob) -> str:
        args = [
            "stdbuf", "-oL", "-eL", "nice", "-n", "10", self.binary,
            "--ros-args", "-r", "__node:=aix5_event_internvl3",
            "-p", "feed_type:=0", "-p", "model_type:=0",
            "-p", f"image:={Path(job.image_path).resolve()}", "-p", "image_type:=0",
            "-p", f"model_file_name:={self.vit_name}",
            "-p", f"llm_model_name:={self.gguf_name}",
            "-p", f"llm_threads:={self.threads}",
            # JSON is a quoted YAML scalar for ROS parameter parsing. Shell
            # quoting alone does not protect prompts containing ': ' or \n.
            "-p", f"user_prompt:={json.dumps(self.prompt, ensure_ascii=False)}", "--log-level", "info",
        ]
        # Keep the model's ROS endpoints away from live detector discovery.
        # Invoke the actual executable so shutdown does not orphan ros2's child.
        return (f"source {shlex.quote(self.setup)} && "
                f"cd {shlex.quote(str(self.run_dir))} && "
                "export ROS_DOMAIN_ID=67 ROS_LOG_DIR=/tmp/aix5-internvl3-logs && "
                "exec " + shlex.join(args))

    async def _infer(self, job: VlmJob) -> str:
        if not Path(job.image_path).is_file():
            raise FileNotFoundError("事件截图已不存在")
        process = await asyncio.create_subprocess_exec(
            "bash", "-c", self._command(job),
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
            start_new_session=True,
        )
        output = deque(maxlen=512)
        async def read_answer():
            while line := await process.stdout.readline():
                decoded = line.decode("utf-8", "replace")
                output.append(decoded)
                if _COMPLETE.search(decoded):
                    title = extract_title("".join(output))
                    if title:
                        return title
                    raise RuntimeError("InternVL3 未返回可用画面描述")
            raise RuntimeError("InternVL3 推理进程在完成前退出")
        try:
            return await asyncio.wait_for(read_answer(), self.timeout)
        except asyncio.TimeoutError as exc:
            raise TimeoutError("InternVL3 画面描述超时") from exc
        finally:
            # Terminate the complete process group even after a parent exits.
            # Drain stdout while waiting so a full pipe cannot block cleanup.
            for sig in (signal.SIGTERM, signal.SIGKILL):
                try:
                    os.killpg(process.pid, sig)
                except ProcessLookupError:
                    pass
                if sig == signal.SIGTERM:
                    try:
                        await asyncio.wait_for(process.communicate(), 5)
                        break
                    except asyncio.TimeoutError:
                        pass
                else:
                    await process.communicate()

    async def _run(self):
        while True:
            try:
                self.wake.clear()
                event = await asyncio.to_thread(self.store.claim_event_ai_job, self.min_interval_seconds)
                if event is None:
                    try:
                        await asyncio.wait_for(self.wake.wait(), 2)
                    except asyncio.TimeoutError:
                        pass
                    continue
                job = VlmJob(event["id"], event["image_path"], event_type=event.get("event_type", ""))
                self.last_started_at = event["ai_started_at"]
                self.active_event_id = job.event_id
                started = time.monotonic()
                try:
                    title = await self._infer(job)
                    self.last_duration_ms = round((time.monotonic() - started) * 1000)
                    await asyncio.to_thread(self.store.update_event_ai_title, job.event_id,
                                            title, "done", None, self.last_duration_ms)
                    self.last_error = None
                    log.info("InternVL3 标题完成 event=%s elapsed_ms=%s", job.event_id, self.last_duration_ms)
                except asyncio.CancelledError:
                    await asyncio.to_thread(self.store.update_event_ai_title, job.event_id,
                                            None, "pending" if self.enabled else "paused", None)
                    raise
                except Exception as exc:
                    self.last_error = str(exc)[:240]
                    retry = event.get("ai_attempts", 0) < 2 and Path(job.image_path).is_file()
                    await asyncio.to_thread(self.store.update_event_ai_title, job.event_id,
                                            None, "pending" if retry else "error", self.last_error,
                                            None, time.time() + 15 if retry else None)
                    log.warning("InternVL3 标题失败 event=%s retry=%s: %s", job.event_id, retry, exc)
                finally:
                    self.active_event_id = None
            except asyncio.CancelledError:
                raise
            except Exception:
                log.exception("InternVL3 队列处理失败")
                await asyncio.sleep(2)


def fallback_event_title(event: dict) -> str:
    if event.get("rule_name"):
        return event["rule_name"]
    target = {"body": "人体", "head": "人头", "face": "人脸", "hand": "人手"}.get(event.get("target_type"), "目标")
    if event.get("event_type") == "target_absent":
        return f"{target}持续缺失"
    return f"检测到{target}"
