from __future__ import annotations
import asyncio, datetime, logging, os, time, uuid, csv, io, json, re
import ipaddress
import base64
import math
import cv2
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from zoneinfo import ZoneInfo
from fastapi import (
    Cookie,
    Depends,
    FastAPI,
    HTTPException,
    Query,
    Request,
    WebSocket,
    WebSocketDisconnect,
)
from fastapi.responses import HTMLResponse, Response, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from .config import CAPTURE_BIN, EVENTS, HOST, PORT, MODELS, DEFAULT_SETTINGS, model_confidence_threshold
from . import codec_tuning
from .hw_capture import manager
from .event_images import make_event_snapshot
from .ddns import DdnsClient, DDNS_PROVIDER_CATALOG, SUPPORTED_PROVIDERS
from .network import snapshot as network_snapshot
from .body_bridge import BodyInferenceBridge, BODY_MODEL
from .vlm import InternVL3EventWorker, VlmJob, fallback_event_title
from .inference import (
    get_detector,
    hbm_runtime,
    prepare_inference_process,
    infer_in_process,
)
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
from .labels import BODY_LABELS, BODY_LABELS_ZH, COCO_GROUPS, COCO_LABELS, COCO_LABELS_ZH, DEFAULT_ENABLED_LABELS
from .metrics import metrics
from .onvif import discover, probe
from .onvif_auth import authenticate as authenticate_onvif, OnvifAuthError
from .onvif_gateway import (
    gateway as onvif_gateway,
    _action_name,
    _fault,
    _local_ipv4,
)
from .onvif_events import OnvifEventHub
from .rtsp_output import RtspOutputManager
from .rules import RuleEngine, matching_detections
from .schemas import (
    CameraConfig,
    CameraPatch,
    CameraLabels,
    CameraOrder,
    Login,
    PasswordChange,
    AccountChange,
    ONVIFProbe,
    RuleConfig,
    RulePatch,
    SettingsConfig,
    SettingsPatch,
    RemoteAccessConfig,
    RemoteAccessPatch,
    LargeModelConfig,
    LargeModelPatch,
)
from pydantic import ValidationError
from .store import Store
from .web_ui import INDEX as WEB_INDEX
from .webrtc import (
    create_offer_answer,
    close_peers,
    peer_camera,
    peer_connections,
    peer_created,
    peer_tracks,
    PeerLimitError,
)

logging.basicConfig(
    level=os.getenv("AIX5_LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
log = logging.getLogger("aix5")


@asynccontextmanager
async def lifespan(app):
    try:
        await startup()
        yield
    finally:
        await shutdown()


app = FastAPI(title="AIX5 AI 视频分析", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)
store = None
tasks = {}
engine = RuleEngine()
inference_sem = asyncio.Semaphore(1)
inference_executor = None
camera_lock = asyncio.Lock()
auth_lock = asyncio.Lock()
settings_lock = asyncio.Lock()
onvif_events = OnvifEventHub()
rtsp_output = None
event_vlm_worker = None
body_bridges = {}
body_bridge_lock = asyncio.Lock()
body_bridge_restarts = 0
ddns_status = {
    "state": "disabled",
    "last_update": None,
    "last_error": None,
    "addresses": {"ipv4": None, "ipv6": None},
    "changed": [],
    "unchanged": [],
}


async def auth(session: str | None = Cookie(default=None, alias="aix5_session")):
    if not store or not store.valid_session(session):
        raise HTTPException(401, "请先登录")
    return True


def camera_view(c):
    view = {
        k: c.get(k)
        for k in (
            "id",
            "name",
            "rtsp_url",
            "source_type",
            "transport",
            "enabled",
            "status",
            "last_error",
            "last_frame_at",
            "width",
            "height",
            "codec",
            "decode_backend",
            "encode_backend",
            "encode_error",
            "video_encoded_frames",
            "video_encode_ms",
            "video_encode_work_ms",
            "video_dropped_frames",
            "rtsp_output_status",
            "rtsp_output_error",
            "rtsp_video_packets",
            "rtsp_audio_packets",
            "rtsp_audio_pcm_chunks",
            "rtsp_audio_pcm_samples",
            "rtsp_audio_dropped_chunks",
            "rtsp_audio_source_sequence",
            "rtsp_mux_queued_frames",
            "python_frame_copies",
            "audio_decode_starts",
            "audio_read_timeouts",
            "audio_decoded_chunks",
            "audio_decoded_samples",
            "decode_frames",
            "decode_fps",
            "source_fps",
            "audio_present",
            "audio_status",
            "audio_codec",
            "audio_sample_rate",
            "audio_channels",
            "audio_level",
            "audio_dbfs",
            "audio_error",
            "preview_frames",
            "inference_frames",
            "last_inference_at",
            "detection_count",
            "inference_latency_ms",
            "inference_preprocess_ms",
            "inference_send_ms",
            "inference_wait_ms",
            "inference_error",
            "model_id",
            "analysis_fps",
            "preview_fps",
        )
    }
    view["enabled_labels"] = c.get("enabled_labels", DEFAULT_ENABLED_LABELS)
    return view


def redact_url(u):
    """Strip user:password from an RTSP/URL so credentials never leave the box."""
    try:
        parts = urlsplit(u or "")
        if parts.username or parts.password:
            host = parts.hostname or ""
            if ":" in host:
                host = f"[{host}]"
            if parts.port:
                host = f"{host}:{parts.port}"
            return urlunsplit(
                (parts.scheme, host, parts.path, parts.query, parts.fragment)
            )
    except Exception:
        return "[无效 URL]"
    return u


async def run_worker(func, *args):
    """Cancellation must not release a BPU/DB resource before its thread exits."""
    task = asyncio.create_task(asyncio.to_thread(func, *args))
    try:
        return await asyncio.shield(task)
    except asyncio.CancelledError:
        await asyncio.gather(task, return_exceptions=True)
        raise


def camera_state(camera):
    cid = camera["id"]
    if camera.get("status") != "running":
        engine.reset_camera(cid)
        camera["present"] = {}
        # A disconnected/disabled source must not leave a stale ONVIF binary
        # sensor in the ``true`` state.
        onvif_events.clear_camera(cid)
def refresh_discovery():
    settings = store.get("settings")
    settings = _reconcile_saved_base_url(settings)
    # Keep ONVIF profile enumeration in sync when the manager dictionary is
    # replaced by a reorder operation or changed by add/delete operations.
    configure_onvif_gateway(settings["base_url"])


def configure_onvif_gateway(base_url=None):
    base_url = base_url or store.get("settings")["base_url"]
    host = urlsplit(base_url).hostname or "127.0.0.1"
    onvif_gateway.configure(
        manager.cameras,
        store.rules,
        base_url,
        event_hub=onvif_events,
        device_id=store.get("device_id"),
        stream_uri=(lambda camera: rtsp_output.stream_uri(camera["id"], host))
        if rtsp_output else None,
        media_profile=rtsp_output.media_profile if rtsp_output else None,
    )


def _reconcile_saved_base_url(settings=None):
    """Replace a stale private IPv4 address after a DHCP/interface change.

    A configured DNS name or public/NAT address is intentional and remains
    untouched.  Only private, loopback, or link-local numeric addresses are
    reconciled with the active LAN interface selected by the kernel.
    """

    settings = dict(settings or store.get("settings", {}))
    configured = str(settings.get("base_url") or "").rstrip("/")
    try:
        parts = urlsplit(configured)
        address = ipaddress.ip_address(parts.hostname or "")
    except ValueError:
        return settings
    if address.version != 4 or not (
        address.is_private or address.is_loopback or address.is_link_local
    ):
        return settings
    current = _local_ipv4()
    if not current or current == parts.hostname:
        return settings
    netloc = current + (f":{parts.port}" if parts.port else "")
    updated = urlunsplit(
        (parts.scheme or "http", netloc, parts.path, parts.query, parts.fragment)
    ).rstrip("/")
    settings["base_url"] = updated
    store.set("settings", settings)
    return settings


def _request_public_base(request: Request):
    """Return the origin the current client actually used.

    Direct LAN requests are authoritative for the advertised ONVIF XAddr and
    RTSP host.  Test clients and loopback health checks fall back to the saved
    public origin so local control-plane tests do not rewrite production data.
    """

    candidate = str(request.base_url).rstrip("/")
    host = urlsplit(candidate).hostname or ""
    if host in {"test", "testserver", "localhost", "127.0.0.1", "::1"}:
        return _reconcile_saved_base_url().get("base_url") or candidate
    try:
        candidate_ip = ipaddress.ip_address(host)
    except ValueError:
        candidate_ip = None
    if candidate_ip is not None and (
        candidate_ip.is_private or candidate_ip.is_loopback or candidate_ip.is_link_local
    ):
        current = _local_ipv4()
        if current and host != current:
            return _reconcile_saved_base_url().get("base_url") or candidate
    return candidate


def _sync_request_public_base(request: Request):
    settings = _reconcile_saved_base_url()
    candidate = _request_public_base(request)
    if candidate != settings.get("base_url"):
        settings["base_url"] = candidate
        store.set("settings", settings)
        configure_onvif_gateway(candidate)
    return candidate


async def refresh_rtsp_credentials():
    if rtsp_output is not None:
        password = await run_worker(store.onvif_password)
        await rtsp_output.configure(store.get("username"), password)


def _remote_access_config() -> dict:
    settings = store.get("settings", {}) if store else {}
    raw = dict(settings.get("remote_access", {}))
    # DDNS is deliberately a five-minute check. Keep older saved intervals
    # readable, but normalize them before validation and scheduling.
    raw["interval_seconds"] = 300
    return RemoteAccessConfig.model_validate(raw).model_dump()


def remote_access_public() -> dict:
    config = _remote_access_config()
    return {
        **config,
        "credential_configured": bool(store and store.ddns_credential()),
        "providers": DDNS_PROVIDER_CATALOG,
        "supported_providers": list(SUPPORTED_PROVIDERS),
        "status": dict(ddns_status),
    }


async def ddns_update_once():
    """Run one DDNS update and retain a redacted status for the settings page."""

    config = _remote_access_config()
    if not config["enabled"]:
        ddns_status.update(state="disabled", last_error=None, changed=[], unchanged=[])
        return remote_access_public()
    credential = await run_worker(store.ddns_credential)
    if not credential:
        ddns_status.update(state="error", last_error="未配置 DNS 凭据", changed=[], unchanged=[])
        return remote_access_public()
    last_key = f"{config['provider']}|{config['hostname']}"
    saved_last = await run_worker(store.get, "ddns_last_addresses", {})
    previous = saved_last.get(last_key, {}) if isinstance(saved_last, dict) else {}
    ddns_status.update(state="updating", last_error=None)
    try:
        result = await DdnsClient().update(config, credential, previous=previous)
        if result.changed:
            updated = dict(previous)
            for record_type in result.changed:
                updated[record_type.lower()] = result.addresses.get(record_type.lower())
            saved_last[last_key] = updated
            await run_worker(store.set, "ddns_last_addresses", saved_last)
        ddns_status.update(
            state="ok",
            last_update=time.time(),
            last_error=None,
            addresses=result.addresses,
            changed=result.changed,
            unchanged=result.unchanged,
        )
    except Exception as exc:
        ddns_status.update(state="error", last_error=str(exc), changed=[], unchanged=[])
        log.warning("DDNS 更新失败: %s", exc)
    return remote_access_public()


async def ddns_loop():
    while True:
        await ddns_update_once()
        await asyncio.sleep(300)


async def restart_ddns_task():
    task = tasks.pop("_ddns", None)
    if task is not None:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
    config = _remote_access_config()
    if config["enabled"] and store.ddns_credential():
        tasks["_ddns"] = asyncio.create_task(ddns_loop())


async def ensure_body_bridge(cid: str):
    global body_bridge_restarts
    async with body_bridge_lock:
        trackers = {}
        camera = manager.cameras.get(cid)
        shared = body_bridges.get("_shared")
        if camera is None or camera.get("model_id") != "body" or not camera.get("enabled", True):
            body_bridges.pop(cid, None)
            if shared is not None and not any(
                item.get("model_id") == "body" and item.get("enabled", True)
                for item in manager.cameras.values()
            ):
                body_bridges.pop("_shared", None)
                await shared.close()
            return
        # The native bridge can exit after a stale capture fd or an external
        # process failure while the application itself stays alive. Recreate
        # the single shared detector before the next camera submits a frame.
        if shared is not None and not shared.is_alive():
            trackers = dict(shared._trackers)
            log.warning("重建人体检测进程: %s", shared.snapshot())
            body_bridge_restarts += 1
            for key, value in list(body_bridges.items()):
                if value is shared:
                    body_bridges.pop(key, None)
            await shared.close()
            shared = None
        if shared is None:
            shared = BodyInferenceBridge("shared", BODY_MODEL)
            await shared.start()
            shared._trackers.update(trackers)
            body_bridges["_shared"] = shared
        body_bridges[cid] = shared


async def inference_loop(cid):
    camera = manager.cameras[cid]
    queue = manager.frame_queues[cid]
    last_infer = -1e20
    while True:
        bgr, jpg, generation = await queue.get()
        if not camera.get("enabled", True) or camera.get("status") != "running":
            continue
        fps = float(camera.get("analysis_fps", 5))
        if camera.get("decode_backend") == "software":
            fps = min(fps, 1.5)
        # Wait for the next slot instead of dropping a frame already sampled
        # at analysis_fps by capture. Two independent drop gates halve AI FPS.
        delay = last_infer + 1 / fps - time.monotonic()
        if delay > 0:
            await asyncio.sleep(delay)
        model_id = camera.get("model_id", "yolo11n")
        try:
            # Consume the freshest frame after waiting for the shared BPU.
            while not queue.empty():
                bgr, jpg, generation = queue.get_nowait()
            if (
                generation != manager.generations.get(cid)
                or camera.get("status") != "running"
            ):
                continue
            last_infer = time.monotonic()
            if model_id == "body":
                # The official detector is one shared TROS node. Its bridge
                # has bounded per-camera in-flight requests, so body frames
                # must be allowed to overlap while the single ROS/BPU
                # pipeline drains them. Serializing this await behind the
                # legacy YOLO semaphore would cap four 5 FPS cameras at one
                # request every ~160 ms.
                bridge = body_bridges.get(cid)
                if bridge is None or not bridge.is_alive():
                    await ensure_body_bridge(cid)
                    bridge = body_bridges.get(cid)
                if bridge is None or not bridge.is_alive():
                    raise RuntimeError("人体检测桥接进程未启动")
                native = manager.native_images.get(cid)
                native_fd = camera.get("_native_fd")
                if native is not None and native_fd is not None:
                    # Hardware capture already provides NV12. Submit it
                    # directly to the TROS Image subscriber; this avoids the
                    # CPU JPEG encode/decode path entirely.
                    result = await bridge.infer_nv12(native, cid, native_fd)
                elif getattr(bgr, "ndim", 0) == 2:
                    raise RuntimeError("人体检测等待硬件采集共享内存就绪")
                else:
                    result = await bridge.infer(bgr, cid, None)
            else:
                async with inference_sem:
                    if inference_executor is None:
                        result = await run_worker(lambda: get_detector(model_id).infer(bgr))
                    else:
                        prepared = await run_worker(prepare_inference_process, bgr)
                        future = asyncio.get_running_loop().run_in_executor(
                            inference_executor,
                            infer_in_process,
                            model_id,
                            prepared,
                            bgr.shape[1],
                            bgr.shape[0],
                        )
                        try:
                            result = await asyncio.shield(future)
                        except asyncio.CancelledError:
                            await asyncio.gather(future, return_exceptions=True)
                            raise
            if (
                generation != manager.generations.get(cid)
                or model_id != camera.get("model_id", "yolo11n")
                or not camera.get("enabled", True)
                or camera.get("status") != "running"
            ):
                continue
            enabled = set(BODY_LABELS) if model_id == "body" else set(camera.get("enabled_labels", DEFAULT_ENABLED_LABELS))
            detections = []
            for detection in result.get("detections", []):
                if model_id == "body":
                    label = detection.get("label", "body")
                else:
                    class_id = detection["class_id"]
                    label = (
                        COCO_LABELS[class_id]
                        if 0 <= class_id < len(COCO_LABELS)
                        else f"class_{class_id}"
                    )
                if label in enabled:
                    detections.append(
                        {
                            **detection,
                            "label": label,
                            "label_zh": BODY_LABELS_ZH.get(label, label) if model_id == "body" else COCO_LABELS_ZH.get(label, label),
                        }
                    )
            result["detections"] = detections
            if model_id == "body" and getattr(bgr, "ndim", 0) == 2:
                height, width = bgr.shape[0] * 2 // 3, bgr.shape[1]
            else:
                height, width = bgr.shape[:2]
            camera.update(
                last_inference=result,
                inference_error=None,
                inference_frames=camera.get("inference_frames", 0) + 1,
                last_inference_at=datetime.datetime.now(
                    datetime.timezone.utc
                ).isoformat(),
                inference_latency_ms=result.get("latency_ms"),
                inference_preprocess_ms=result.get("preprocess_ms"),
                inference_send_ms=result.get("send_ms"),
                inference_wait_ms=result.get("wait_ms"),
                detection_count=len(detections),
                detection_payload={
                    "camera_id": cid,
                    "width": width,
                    "height": height,
                    "detections": detections,
                },
            )
            evaluated_rules = {rule["id"]: rule for rule in store.rules(cid)}
            events, present = engine.evaluate(
                cid,
                detections,
                list(evaluated_rules.values()),
                time.time(),
                image_size=(width, height),
            )
            camera["present"] = present
            camera_state(camera)
            if not events:
                onvif_events.sync_active(cid, engine.active_rules(cid))
                continue
            settings = _reconcile_saved_base_url(store.get("settings"))
            base = settings.get("base_url", "").rstrip("/")

            def rule_event_is_current(event):
                key = (cid, event["rule_id"], event["target_type"])
                current = next(
                    (rule for rule in store.rules(cid) if rule["id"] == event["rule_id"]),
                    None,
                )
                original = evaluated_rules.get(event["rule_id"])
                return (
                    key in engine.active_rules(cid)
                    and current is not None
                    and original is not None
                    and RuleConfig.model_validate(current).model_dump(exclude={"name"})
                    == RuleConfig.model_validate(original).model_dump(exclude={"name"})
                )

            for event in events:
                if not rule_event_is_current(event):
                    continue
                # Each event has its own relevant targets, even when several
                # rules fire on the same frame. Absence events have no target
                # geometry, including when a person is outside the zone.
                boxes = [] if event["event_type"] == "target_absent" else matching_detections(
                    detections, evaluated_rules[event["rule_id"]],
                    event["target_type"], (width, height),
                )
                snapshot_frame = bgr
                if model_id == "body" and getattr(bgr, "ndim", 0) == 2:
                    snapshot_frame = await run_worker(
                        cv2.cvtColor, bgr, cv2.COLOR_YUV2BGR_NV12
                    )
                image = await run_worker(make_event_snapshot, snapshot_frame, boxes)
                if not image:
                    raise RuntimeError("事件截图编码失败")
                if generation != manager.generations.get(cid) or not rule_event_is_current(event):
                    continue
                eid = str(uuid.uuid4())
                payload = {
                    "id": eid,
                    "camera_id": cid,
                    "camera_name": camera["name"],
                    "rule_id": event["rule_id"],
                    "rule_name": event["rule_name"],
                    "event_type": event["event_type"],
                    "target_type": event["target_type"],
                    "confidence": event["confidence"],
                    "bbox": event["bbox"],
                    # Keep detection geometry as metadata. The persisted JPEG
                    # stays clean for VLM input, while the web page draws the
                    # matching targets in an external canvas overlay.
                    "bboxes": [detection["bbox"] for detection in boxes],
                    "frame_width": width,
                    "frame_height": height,
                    "timestamp": datetime.datetime.now(
                        datetime.timezone.utc
                    ).isoformat(),
                    "screenshot_url": f"{base}/api/events/{eid}/image?token={store.get('ha_token')}",
                    "created": time.time(),
                    "image_path": str(EVENTS / f"{eid}.jpg"),
                    "size": len(image),
                    # The event is visible immediately with the rule title;
                    # InternVL3 fills ai_title asynchronously after the
                    # screenshot has been persisted.
                    "ai_title": fallback_event_title(event),
                    "ai_status": "pending" if event_vlm_worker and event_vlm_worker.enabled else "disabled",
                }
                await run_worker(store.insert_event, payload, image)
                if event_vlm_worker and event_vlm_worker.enabled:
                    event_vlm_worker.enqueue(
                        VlmJob(
                            event_id=eid,
                            image_path=payload["image_path"],
                            camera_name=camera["name"],
                            event_type=event["event_type"],
                            target_type=event["target_type"],
                        )
                    )
                # Persistence yields to rule edits/deletion. Never publish an
                # old-condition trigger into the newly configured rule sensor.
                if rule_event_is_current(event):
                    onvif_events.publish_trigger(cid, {**event, "event_id": eid})
            # One sensor aggregates a rule's targets. Publish newly triggered
            # targets first so a same-frame target handoff cannot pulse false.
            onvif_events.sync_active(cid, engine.active_rules(cid))
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            if model_id == "body":
                try:
                    await ensure_body_bridge(cid)
                except Exception:
                    log.exception("人体检测桥接重启失败 camera=%s", cid)
            camera["inference_error"] = str(exc)
            camera.update(
                detection_count=0,
                present={},
                detection_payload={"camera_id": cid, "detections": []},
            )
            engine.reset_camera(cid)
            onvif_events.clear_camera(cid)
            camera_state(camera)
            log.exception("inference camera=%s", cid)


async def startup():
    global store, inference_executor, rtsp_output, event_vlm_worker
    onvif_events.reset()
    if hbm_runtime is not None:
        inference_executor = ProcessPoolExecutor(
            max_workers=1, mp_context=multiprocessing.get_context("spawn")
        )
    store = await run_worker(Store)
    event_vlm_worker = InternVL3EventWorker(store, _large_model_config())
    rtsp_output = RtspOutputManager(manager, store.root)
    manager.status_listener = camera_state
    settings = _reconcile_saved_base_url(store.get("settings"))
    manager.preview_resolution = settings.get("preview_resolution", "960x540")
    manager.allow_software_fallback = settings.get("allow_software_fallback", False)
    codec_tuning.allow_software_fallback = manager.allow_software_fallback
    for camera in store.cameras():
        # Existing enabled cameras are moved to the official body/MOT model.
        # Disabled legacy cameras remain editable until they are enabled.
        if camera.get("enabled", True) and camera.get("model_id") != "body":
            camera["model_id"] = "body"
            camera["enabled_labels"] = list(BODY_LABELS)
            store.save_camera(camera)
            for rule in store.rules(camera["id"]):
                if rule.get("target_labels") != ["body"]:
                    rule["target_labels"] = ["body"]
                    store.save_rule(rule)
        # Validate persisted config and discard legacy runtime fields.
        config = CameraConfig.model_validate(camera).model_dump()
        camera = {**camera, **config, "status": "disconnected", "last_error": None}
        await manager.add(camera)
        if camera.get("model_id") == "body":
            await ensure_body_bridge(camera["id"])
    refresh_discovery()
    # Populate all rule identities before an inference task can emit its first
    # formal trigger, including while another camera is still starting.
    for camera_id in manager.cameras:
        tasks[camera_id] = asyncio.create_task(inference_loop(camera_id))
    await refresh_rtsp_credentials()
    await rtsp_output.start()
    await onvif_gateway.start_discovery()
    tasks["_retention"] = asyncio.create_task(retention_loop())
    await restart_ddns_task()
    await event_vlm_worker.start()


async def retention_loop():
    while True:
        try:
            settings = _reconcile_saved_base_url(store.get("settings"))
            await run_worker(
                store.purge,
                settings.get("retention_days", 7),
                int(settings.get("max_event_storage_mb", 2048)) * 1024 * 1024,
            )
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("事件保留清理失败")
        await asyncio.sleep(300)


async def shutdown():
    global store, inference_executor, rtsp_output, event_vlm_worker
    # Stop media consumers before closing capture fds and BPU resources.
    if rtsp_output is not None:
        await rtsp_output.stop()
    if event_vlm_worker is not None:
        await event_vlm_worker.stop()
        event_vlm_worker = None
    await close_peers()
    # Cancel inference loops before closing their bridge, otherwise a close
    # wakes pending requests and they can spawn a new pair during shutdown.
    for task in tasks.values():
        task.cancel()
    await asyncio.gather(*tasks.values(), return_exceptions=True)
    tasks.clear()
    for bridge in set(body_bridges.values()):
        await bridge.close()
    body_bridges.clear()
    if inference_executor is not None:
        executor, inference_executor = inference_executor, None
        await asyncio.to_thread(executor.shutdown, wait=True, cancel_futures=True)
    await manager.close()
    await onvif_gateway.stop()
    manager.status_listener = None
    await close_peers()
    if store:
        store.close()
        store = None
    rtsp_output = None
    onvif_events.reset()


@app.get("/healthz")
async def healthz():
    return {"ok": True, "version": "0.1.0", "capture_bin": CAPTURE_BIN}


def set_session_cookie(response, token, request):
    response.set_cookie(
        "aix5_session",
        token,
        max_age=43200,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
        path="/",
    )


@app.post("/api/auth/login")
async def login(req: Login, response: Response, request: Request):
    async with auth_lock:
        if req.username != store.get("username", "admin"):
            raise HTTPException(401, "用户名或密码错误")
        try:
            await run_worker(
                PasswordHasher().verify, store.get("password_hash"), req.password
            )
        except (VerificationError, InvalidHashError):
            raise HTTPException(401, "用户名或密码错误")
        await run_worker(store.set_onvif_password, req.password)
        await refresh_rtsp_credentials()
        set_session_cookie(response, store.create_session(), request)
        return {"ok": True}


@app.post("/api/auth/password")
async def change_password(
    req: PasswordChange, response: Response, request: Request, _: bool = Depends(auth)
):
    async with auth_lock:
        try:
            await run_worker(
                PasswordHasher().verify,
                store.get("password_hash"),
                req.current_password,
            )
        except (VerificationError, InvalidHashError):
            raise HTTPException(400, "当前密码错误")
        password_hash = await run_worker(PasswordHasher().hash, req.new_password)
        store.change_password(password_hash, req.new_password)
        await refresh_rtsp_credentials()
        set_session_cookie(response, store.create_session(), request)
        return {"ok": True}


@app.get("/api/auth/account")
async def account(_: bool = Depends(auth)):
    return {"username": store.get("username"), "single_user": True}


@app.patch("/api/auth/account")
async def change_account(
    req: AccountChange,
    response: Response,
    request: Request,
    session: str | None = Cookie(default=None, alias="aix5_session"),
    _: bool = Depends(auth),
):
    async with auth_lock:
        # Recheck after taking the lock: another account update may have
        # revoked this request's session while password hashing was running.
        if not store.valid_session(session):
            raise HTTPException(401, "请重新登录")
        try:
            await run_worker(
                PasswordHasher().verify,
                store.get("password_hash"),
                req.current_password,
            )
        except (VerificationError, InvalidHashError):
            raise HTTPException(400, "当前密码错误")
        username = req.username if req.username is not None else store.get("username")
        password_hash = (
            await run_worker(PasswordHasher().hash, req.new_password)
            if req.new_password
            else None
        )
        store.change_account(username, password_hash, req.new_password or req.current_password)
        await refresh_rtsp_credentials()
        set_session_cookie(response, store.create_session(), request)
        return {"ok": True, "username": username, "single_user": True}


@app.post("/api/auth/logout")
async def logout(
    response: Response, session: str | None = Cookie(default=None, alias="aix5_session")
):
    if session:
        store.logout(session)
    response.delete_cookie("aix5_session", path="/")
    return {"ok": True}


@app.get("/api/system/status")
async def status(request: Request, _: bool = Depends(auth)):
    system = metrics.snapshot()
    system["webrtc_viewers"] = len(peer_connections)
    # Stale or hidden viewers keep costing packetization and SRTP work, so
    # expose each peer's state, age and delivered/dropped frame counts.
    now = time.monotonic()
    peers = []
    for pc, camera_id in peer_camera.items():
        track = peer_tracks.get(pc)
        peers.append(
            {
                "camera_id": camera_id,
                "state": pc.connectionState,
                "age_seconds": round(now - peer_created.get(pc, now), 1),
                "frames_out": getattr(track, "frames_out", 0),
                "dropped": getattr(track, "dropped", 0),
                "queued": track.queue.qsize() if track is not None else 0,
            }
        )
    system["webrtc_peers"] = peers
    system["webrtc_codec"] = "H264 on demand"
    system["video_encoders"] = list(codec_tuning.encoder_states.values())
    system["rtsp_output"] = rtsp_output.snapshot() if rtsp_output else None
    system["event_description"] = event_vlm_worker.snapshot() if event_vlm_worker else {"enabled": False}
    bridge = body_bridges.get("_shared")
    system["body_detection"] = {**(bridge.snapshot() if bridge else {"alive": False}),
                                "restarts": body_bridge_restarts}
    return {
        "system": system,
        "cameras": [camera_view(c) for c in manager.cameras.values()],
        "storage": public_settings(request),
    }


@app.get("/api/audio/status")
async def audio_status(_: bool = Depends(auth)):
    fields = (
        "id",
        "audio_present",
        "audio_status",
        "audio_codec",
        "audio_level",
        "audio_dbfs",
    )
    return [
        {key: camera.get(key) for key in fields} for camera in manager.cameras.values()
    ]


@app.get("/api/cameras")
async def cameras(_: bool = Depends(auth)):
    return [camera_view(c) for c in manager.cameras.values()]


@app.put("/api/cameras/order")
async def reorder_cameras(req: CameraOrder, _: bool = Depends(auth)):
    async with camera_lock:
        try:
            store.reorder_cameras(req.camera_ids)
        except ValueError as exc:
            raise HTTPException(409, str(exc))
        # Keep camera objects, workers, queues and peer connections intact.
        manager.cameras = {cid: manager.cameras[cid] for cid in req.camera_ids}
        refresh_discovery()
        return [camera_view(c) for c in manager.cameras.values()]


@app.post("/api/cameras")
async def add_camera(req: CameraConfig, _: bool = Depends(auth)):
    async with camera_lock:
        if len(manager.cameras) >= 4:
            raise HTTPException(409, "最多支持 4 路摄像头")
        camera = {
            **req.model_dump(),
            "id": str(uuid.uuid4()),
            "source_type": "rtsp",
            "created_at": time.time(),
        }
        store.save_camera(camera)
        await manager.add(camera)
        tasks[camera["id"]] = asyncio.create_task(inference_loop(camera["id"]))
        refresh_discovery()
        return camera_view(camera)


@app.patch("/api/cameras/{cid}")
async def update_camera(cid: str, req: CameraPatch, _: bool = Depends(auth)):
    async with camera_lock:
        camera = manager.cameras.get(cid)
        if not camera:
            raise HTTPException(404, "摄像头不存在")
        try:
            config = CameraConfig.model_validate(
                {**camera, **req.model_dump(exclude_unset=True)}
            ).model_dump()
        except ValidationError as exc:
            raise HTTPException(422, exc.errors(include_context=False))
        if config.get("model_id") == "body":
            config["enabled_labels"] = list(BODY_LABELS)
        restart = any(
            camera.get(k) != config[k] for k in ("rtsp_url", "transport", "enabled")
        )
        changed = any(
            camera.get(k) != config[k] for k in ("model_id", "enabled_labels")
        )
        camera.update(config)
        store.save_camera(camera)
        if changed or camera.get("model_id") == "body":
            await ensure_body_bridge(cid)
        if restart:
            await manager.workers[cid].reconnect()
            await manager.reconfigure_audio(cid)
            await close_peers(cid)
        if changed:
            manager.clear_frames(cid)
            engine.reset_camera(cid)
            onvif_events.clear_camera(cid)
            camera_state(camera)
        refresh_discovery()
        return camera_view(camera)


@app.patch("/api/cameras/{cid}/labels")
async def update_camera_labels(cid: str, req: CameraLabels, _: bool = Depends(auth)):
    return await update_camera(
        cid, CameraPatch(enabled_labels=req.enabled_labels), True
    )


@app.post("/api/cameras/{cid}/reconnect")
async def reconnect(cid: str, _: bool = Depends(auth)):
    async with camera_lock:
        if cid not in manager.workers:
            raise HTTPException(404, "摄像头不存在")
        if not manager.cameras[cid].get("enabled", True):
            raise HTTPException(409, "摄像头已停用，请先启用")
        manager.cameras[cid].pop("encode_error", None)
        await manager.workers[cid].reconnect()
        await manager.reconfigure_audio(cid)
        await close_peers(cid)
        return {"ok": True}


@app.delete("/api/cameras/{cid}")
async def delete_camera(cid: str, _: bool = Depends(auth)):
    async with camera_lock:
        if cid not in manager.cameras:
            raise HTTPException(404, "摄像头不存在")
        task = tasks.pop(cid, None)
        if task:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        await manager.remove(cid)
        body_bridges.pop(cid, None)
        await ensure_body_bridge(cid)
        await close_peers(cid)
        engine.reset_camera(cid)
        store.delete_camera(cid)
        onvif_events.remove_camera(cid)
        refresh_discovery()
        return {"ok": True}


@app.post("/api/onvif/discover")
async def onvif(request: Request, _: bool = Depends(auth)):
    _sync_request_public_base(request)
    devices = await discover()
    # The gateway also answers WS-Discovery for Home Assistant. Keep it out of
    # its own camera picker so users do not accidentally add AIX5 as a source.
    base_host = urlsplit(store.get("settings", {}).get("base_url", "")).hostname
    return [device for device in devices if not base_host or device.get("host") != base_host]


@app.post("/api/onvif/probe")
async def onvif_probe(req: ONVIFProbe, _: bool = Depends(auth)):
    try:
        return await probe(req.host, req.port, req.username, req.password)
    except Exception as exc:
        log.warning("ONVIF probe failed host=%s error=%s", req.host, exc)
        raise HTTPException(502, "ONVIF 连接或认证失败，请检查地址、端口和账号密码")


@app.get("/api/onvif/events")
async def onvif_event_status(_: bool = Depends(auth)):
    """Return current PullPoint state for diagnostics and integration QA."""

    return onvif_events.snapshot()


async def _onvif_base(request: Request):
    return _sync_request_public_base(request)


async def _onvif_basic_auth(request: Request, body: str = ""):
    """Verify Basic or WS-Security credentials with replay protection."""
    async with auth_lock:
        try:
            await run_worker(
                authenticate_onvif, store, request.headers.get("authorization", ""), body
            )
            await refresh_rtsp_credentials()
        except OnvifAuthError as exc:
            raise HTTPException(
                401, str(exc), headers={"WWW-Authenticate": 'Basic realm="AIX5 ONVIF"'}
            ) from None


@app.post("/onvif/{service}")
async def onvif_service(service: str, request: Request):
    if service not in {
        "device_service", "media_service", "events_service", "analytics_service"
    }:
        raise HTTPException(404, "ONVIF 服务不存在")
    body = (await request.body()).decode("utf-8", "replace")
    # ONVIF clients read UTC before calculating a WSSE digest with clock skew.
    if not (service == "device_service" and _action_name(body) == "GetSystemDateAndTime"):
        try:
            await _onvif_basic_auth(request, body)
        except HTTPException as exc:
            return Response(_fault(exc.detail, "NotAuthorized"), status_code=401,
                            media_type="application/soap+xml", headers=exc.headers)
    request_base = await _onvif_base(request)
    return Response(
        await onvif_gateway.handle(service, body, request_base),
        media_type="application/soap+xml",
    )


@app.post("/onvif/events/subscriptions/{token}")
async def onvif_subscription(token: str, request: Request):
    body = (await request.body()).decode("utf-8", "replace")
    try:
        await _onvif_basic_auth(request, body)
    except HTTPException as exc:
        return Response(_fault(exc.detail, "NotAuthorized"), status_code=401,
                        media_type="application/soap+xml", headers=exc.headers)
    await _onvif_base(request)
    envelope_body = re.search(
        r"<(?:[\w.-]+:)?Body\b[^>]*>(.*?)</(?:[\w.-]+:)?Body>",
        body,
        re.DOTALL,
    )
    action = re.search(
        r"<(?:[\w.-]+:)?([A-Za-z][\w.-]*)\b",
        envelope_body.group(1) if envelope_body else body,
    )
    action_name = action.group(1) if action else ""
    return Response(
        await onvif_gateway.pull(token, action_name, body),
        media_type="application/soap+xml",
    )


@app.get("/onvif/snapshots/{cid}.jpg")
async def onvif_snapshot(cid: str, request: Request):
    """Snapshot URI advertised by the ONVIF Media service."""

    await _onvif_basic_auth(request)
    if cid not in manager.cameras:
        raise HTTPException(404, "摄像头不存在")
    image = manager.frames.get(cid) or await run_worker(manager.snapshot, cid)
    if not image:
        raise HTTPException(404, "尚未收到视频帧")
    return Response(image, media_type="image/jpeg", headers={"Cache-Control": "no-store"})


@app.get("/api/models")
async def models(_: bool = Depends(auth)):
    return [
        {"id": k, **v, "available": bool(v["path"] and Path(v["path"]).exists())}
        for k, v in MODELS.items()
    ]


@app.get("/api/detection-labels")
async def detection_labels(_: bool = Depends(auth)):
    # The deployed indoor-security model exposes the body class only. Keep the
    # endpoint narrow so both AI display and rule editing cannot select COCO
    # objects that the active model never produces.
    return [{"id": label, "name": BODY_LABELS_ZH[label], "group": "人体"} for label in BODY_LABELS]


@app.get("/api/cameras/{cid}/rules")
async def get_rules(cid: str, _: bool = Depends(auth)):
    return store.rules(cid)


@app.get("/api/rules")
async def get_all_rules(_: bool = Depends(auth)):
    cameras = {camera["id"]: camera for camera in store.cameras()}
    return [
        {**rule, "camera_name": cameras.get(rule["camera_id"], {}).get("name", rule["camera_id"])}
        for rule in store.rules(newest_first=True)
    ]


@app.get("/api/cameras/{cid}/rule-options")
async def get_rule_options(cid: str, _: bool = Depends(auth)):
    camera = manager.cameras.get(cid)
    if camera is None:
        raise HTTPException(404, "摄像头不存在")
    model_id = camera.get("model_id", "yolo11n")
    model = MODELS[model_id]
    threshold = model_confidence_threshold(model_id)
    enabled = set(BODY_LABELS) if model_id == "body" else set(camera.get("enabled_labels", DEFAULT_ENABLED_LABELS))
    labels = [
        {"id": label, "name": BODY_LABELS_ZH.get(label, COCO_LABELS_ZH.get(label, label)) if model_id == "body" else COCO_LABELS_ZH.get(label, label)}
        for label in model["labels"] if label in enabled
    ]
    return {
        "camera_id": cid,
        "model_id": model_id,
        "model_name": model["name"],
        "confidence_threshold": threshold,
        "default_confidence_threshold": threshold,
        "min_confidence_threshold": threshold,
        "max_confidence_threshold": 0.99,
        "enabled_labels": labels,
        "event_types": [
            {"id": "target_detected", "name": "目标检测", "requires_zone": False},
            {"id": "target_entered_zone", "name": "区域检测", "requires_zone": True},
        ],
    }


def validate_rule_threshold(camera, threshold, previous=None):
    floor = model_confidence_threshold(camera.get("model_id", "yolo11n"))
    if threshold < floor and (previous is None or threshold != previous):
        raise HTTPException(422, f"规则置信度不能低于当前算法的检测阈值 {floor:g}")


@app.post("/api/cameras/{cid}/rules")
async def add_rule(cid: str, req: RuleConfig, _: bool = Depends(auth)):
    if cid not in manager.cameras:
        raise HTTPException(404, "摄像头不存在")
    target_labels = ["body"] if manager.cameras[cid].get("model_id") == "body" else req.target_labels
    invalid = [x for x in target_labels if x not in set(COCO_LABELS)]
    if invalid:
        raise HTTPException(422, "不支持的目标类别：" + ", ".join(invalid))
    disabled = [
        x
        for x in target_labels
        if x
        not in set(manager.cameras[cid].get("enabled_labels", DEFAULT_ENABLED_LABELS))
    ]
    if disabled:
        raise HTTPException(422, "类别未在该摄像头启用：" + ", ".join(disabled))
    r = req.model_dump()
    r["target_labels"] = target_labels
    if "confidence_threshold" not in req.model_fields_set:
        r["confidence_threshold"] = model_confidence_threshold(manager.cameras[cid].get("model_id", "yolo11n"))
    validate_rule_threshold(manager.cameras[cid], r["confidence_threshold"])
    r.update(id=str(uuid.uuid4()), camera_id=cid)
    store.save_rule(r)
    camera = manager.cameras[cid]
    onvif_events.register_rule(
        cid, r, camera_name=camera.get("name", cid),
        camera_enabled=camera.get("enabled", True),
    )
    return r


@app.patch("/api/rules/{rid}")
async def patch_rule(rid: str, req: RulePatch, _: bool = Depends(auth)):
    old = next((r for r in store.rules() if r["id"] == rid), None)
    if not old:
        raise HTTPException(404, "规则不存在")
    cam = manager.cameras.get(old["camera_id"])
    if not cam:
        raise HTTPException(404, "摄像头不存在")
    try:
        updated = RuleConfig.model_validate({**old, **req.model_dump(exclude_unset=True)})
    except ValidationError as exc:
        raise HTTPException(422, json.loads(exc.json())) from exc
    invalid = [x for x in updated.target_labels if x not in set(COCO_LABELS)]
    if invalid:
        raise HTTPException(422, "不支持的目标类别：" + ", ".join(invalid))
    disabled = [
        x
        for x in updated.target_labels
        if x not in set(cam.get("enabled_labels", DEFAULT_ENABLED_LABELS))
    ]
    if disabled and updated.target_labels != old.get("target_labels"):
        raise HTTPException(422, "类别未在该摄像头启用：" + ", ".join(disabled))
    r = updated.model_dump()
    validate_rule_threshold(cam, r["confidence_threshold"], old.get("confidence_threshold"))
    r.update(id=rid, camera_id=old["camera_id"])
    store.save_rule(r)
    # A display-name change keeps both the rule episode and its ONVIF identity.
    changed_conditions = (
        RuleConfig.model_validate(old).model_dump(exclude={"name"})
        != RuleConfig.model_validate(r).model_dump(exclude={"name"})
    )
    if changed_conditions:
        onvif_events.clear_rule(old["camera_id"], rid)
        engine.drop_rule(rid)
    onvif_events.register_rule(
        old["camera_id"], r, camera_name=cam.get("name", old["camera_id"]),
        camera_enabled=cam.get("enabled", True),
    )
    return r


@app.delete("/api/rules/{rid}")
async def remove_rule(rid: str, _: bool = Depends(auth)):
    old = next((r for r in store.rules() if r["id"] == rid), None)
    if not old:
        raise HTTPException(404, "规则不存在")
    store.delete_rule(rid)
    onvif_events.remove_rule(old["camera_id"], rid)
    engine.drop_rule(rid)
    return {"ok": True}


def _event_timezone():
    return ZoneInfo(store.get("settings", {}).get("timezone", "Asia/Shanghai"))


def _event_time(value, zone):
    if value is None:
        return None
    try:
        # Timeline values are UTC epoch seconds; date/time controls can submit
        # ISO local time and are interpreted in the configured system timezone.
        try:
            stamp = float(value)
        except (ValueError, TypeError):
            parsed = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                local = parsed.replace(tzinfo=zone)
                # Reject nonexistent wall times during a daylight-saving jump.
                if datetime.datetime.fromtimestamp(local.timestamp(), zone).replace(tzinfo=None) != parsed:
                    raise ValueError("nonexistent local time")
                parsed = local
            stamp = parsed.timestamp()
        if not math.isfinite(stamp):
            raise ValueError("non-finite time")
        datetime.datetime.fromtimestamp(stamp, datetime.timezone.utc)
        return stamp
    except (ValueError, TypeError, OverflowError, OSError) as exc:
        raise HTTPException(422, "日期时间无效，请按系统时区选择有效时间") from exc


def _event_time_range(start, end):
    zone = _event_timezone()
    first, last = _event_time(start, zone), _event_time(end, zone)
    if first is not None and last is not None and first >= last:
        raise HTTPException(422, "结束时间必须晚于开始时间")
    return first, last


def _event_cursor(value):
    if value is None:
        return None
    try:
        if len(value) > 1024:
            raise ValueError("cursor too large")
        raw = base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True)
        parsed = json.loads(raw)
        if not isinstance(parsed, list) or len(parsed) != 2:
            raise ValueError("invalid cursor shape")
        stamp, eid = parsed
        if (type(stamp) not in (int, float) or not math.isfinite(stamp)
                or not isinstance(eid, str) or not eid or len(eid) > 256):
            raise ValueError("invalid cursor values")
        stamp = float(stamp)
        datetime.datetime.fromtimestamp(stamp, datetime.timezone.utc)
        return stamp, eid
    except (ValueError, TypeError, OverflowError, OSError) as exc:
        raise HTTPException(422, "分页位置无效，请重新筛选事件") from exc


def _encode_event_cursor(row):
    return base64.urlsafe_b64encode(
        json.dumps([row["created"], row["id"]], separators=(",", ":")).encode()
    ).decode().rstrip("=")


@app.get("/api/events/page")
async def event_page(
    request: Request,
    camera_id: str | None = None,
    event_type: str | None = None,
    target_type: str | None = None,
    start: str | None = None,
    end: str | None = None,
    cursor: str | None = None,
    offset: int = Query(default=0, ge=0, le=1_000_000),
    limit: int = Query(default=60, ge=1, le=200),
    _: bool = Depends(auth),
):
    first, last = _event_time_range(start, end)
    page = await run_worker(store.event_page, camera_id, event_type, target_type,
                            first, last, _event_cursor(cursor), limit, offset)
    page["next_cursor"] = (
        _encode_event_cursor(page["items"][-1]) if page["has_more"] else None
    )
    page["items"] = _public_event_rows(page["items"], request)
    return page


@app.get("/api/events/timeline")
async def event_timeline(
    date: str,
    camera_id: str | None = None,
    event_type: str | None = None,
    target_type: str | None = None,
    _: bool = Depends(auth),
):
    try:
        day = datetime.date.fromisoformat(date)
        if day.isoformat() != date:
            raise ValueError("expected YYYY-MM-DD")
        zone = _event_timezone()
        start = datetime.datetime.combine(day, datetime.time.min, zone).timestamp()
        end = datetime.datetime.combine(day + datetime.timedelta(days=1), datetime.time.min, zone).timestamp()
    except (ValueError, OverflowError) as exc:
        raise HTTPException(422, "日期无效，请使用 YYYY-MM-DD") from exc
    counts = await run_worker(store.event_timeline, start, end, camera_id, event_type, target_type)
    buckets = [
        {"start": start + index * 300, "end": min(end, start + (index + 1) * 300),
         "count": counts.get(index, 0)}
        for index in range(math.ceil((end - start) / 300))
    ]
    return {"date": date, "timezone": zone.key, "start": start, "end": end,
            "now": time.time(), "total": sum(counts.values()), "buckets": buckets}


@app.get("/api/events/summary")
async def event_summary(_: bool = Depends(auth)):
    summary = await run_worker(store.event_summary)
    settings = store.get("settings", {})
    return {**summary, "retention_days": settings.get("retention_days", 7),
            "max_event_storage_mb": settings.get("max_event_storage_mb", 2048)}


@app.get("/api/events/titles")
async def event_titles(ids: str = Query(max_length=8000), _: bool = Depends(auth)):
    event_ids = list(dict.fromkeys(part for part in ids.split(",") if part))
    if len(event_ids) > 200:
        raise HTTPException(422, "一次最多读取200条事件标题")
    return await run_worker(store.event_ai_titles, event_ids)


@app.get("/api/events")
async def events(
    request: Request,
    camera_id: str | None = None,
    event_type: str | None = None,
    target_type: str | None = None,
    limit: int = 100,
    start: str | None = None,
    end: str | None = None,
    _: bool = Depends(auth),
):
    first, last = _event_time_range(start, end)
    rows = await run_worker(store.events, camera_id, max(1, min(limit, 500)),
                            event_type, target_type, first, last)
    return _public_event_rows(rows, request)


@app.get("/api/events/export")
async def export_events(
    request: Request,
    format: str = "json",
    camera_id: str | None = None,
    event_type: str | None = None,
    target_type: str | None = None,
    start: str | None = None,
    end: str | None = None,
    _: bool = Depends(auth),
):
    first, last = _event_time_range(start, end)
    format = format.lower()
    if format not in {"json", "csv"}:
        raise HTTPException(422, "导出格式必须为 JSON 或 CSV")
    # Resolve public addresses before headers are sent. Keep each DB read and
    # serialization bounded; no transaction/lock is held while sending a chunk.
    base = _sync_request_public_base(request)
    token = store.get("ha_token")
    export_store = store
    fields = [
        "id",
        "timestamp",
        "camera_name",
        "event_type",
        "target_type",
        "confidence",
        "ai_title",
        "screenshot_url",
    ]

    async def batches():
        cursor = None
        while True:
            rows = await run_worker(export_store.event_batch, camera_id, event_type,
                                    target_type, first, last, cursor, 500)
            if not rows:
                return
            yield _public_event_rows(rows, request, base=base, token=token)
            cursor = rows[-1]["created"], rows[-1]["id"]
            if len(rows) < 500:
                return

    async def content():
        if format == "json":
            yield b"["
            comma = False
            async for rows in batches():
                text = ",".join(json.dumps(row, ensure_ascii=False) for row in rows)
                yield (("," if comma else "") + text).encode("utf-8")
                comma = True
            yield b"]"
            return
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=fields)
        writer.writeheader()
        yield out.getvalue().encode("utf-8-sig")
        async for rows in batches():
            out.seek(0)
            out.truncate()
            for row in rows:
                writer.writerow({k: row.get(k, "") for k in fields})
            yield out.getvalue().encode("utf-8")

    return StreamingResponse(
        content(), media_type="text/csv" if format == "csv" else "application/json",
        headers={"Content-Disposition": f'attachment; filename="aix5-events.{format}"'},
    )


@app.get("/api/events/{eid}/image")
async def event_image(
    eid: str,
    token: str | None = None,
    session: str | None = Cookie(default=None, alias="aix5_session"),
):
    if not ((token and token == store.get("ha_token")) or store.valid_session(session)):
        raise HTTPException(401, "请先登录")
    event = store.event(eid)
    if not event:
        raise HTTPException(404, "事件不存在")
    p = Path(event["image_path"])
    return (
        Response(p.read_bytes(), media_type="image/jpeg")
        if p.is_file()
        else (_ for _ in ()).throw(HTTPException(404, "截图不存在"))
    )


@app.get("/api/storage/status")
async def storage_status(_: bool = Depends(auth)):
    return await run_worker(store.storage_status)


@app.post("/api/storage/cleanup")
async def storage_cleanup(_: bool = Depends(auth)):
    return await run_worker(store.cleanup_storage)


def public_settings(request: Request | None = None):
    if request is not None:
        _sync_request_public_base(request)
    settings = {**DEFAULT_SETTINGS, **store.get("settings", {})}
    settings["remote_access"] = remote_access_public()
    return settings


def _public_event_rows(rows, request: Request, *, base=None, token=None):
    """Rebuild screenshot origins from the current public address.

    Older event payloads may contain an origin captured before a DHCP change.
    Keep their stored payload untouched while returning a usable URL to the
    current client.
    """

    base = base if base is not None else _sync_request_public_base(request)
    token = token if token is not None else store.get("ha_token")
    result = []
    for row in rows:
        item = dict(row)
        if item.get("id"):
            item["screenshot_url"] = (
                f"{base}/api/events/{item['id']}/image?token={token}"
            )
        result.append(item)
    return result


@app.get("/api/settings")
async def settings(request: Request, _: bool = Depends(auth)):
    return public_settings(request)


def _large_model_config():
    return LargeModelConfig.model_validate(store.get("settings", {}).get("large_model", {})).model_dump()


def large_model_public():
    return {
        **_large_model_config(),
        "model_name": "InternVL3 1B",
        "default_prompt": DEFAULT_SETTINGS["large_model"]["prompt"],
        "status": event_vlm_worker.snapshot() if event_vlm_worker else {"enabled": False, "available": False},
    }


@app.get("/api/large-model")
async def get_large_model(_: bool = Depends(auth)):
    return large_model_public()


@app.patch("/api/large-model")
async def patch_large_model(req: LargeModelPatch, _: bool = Depends(auth)):
    async with settings_lock:
        try:
            config = LargeModelConfig.model_validate({**_large_model_config(), **req.model_dump(exclude_unset=True)}).model_dump()
        except ValidationError as exc:
            raise HTTPException(422, exc.errors(include_context=False))
        saved = store.get("settings", {})
        saved["large_model"] = config
        store.set("settings", saved)
        if event_vlm_worker is not None:
            await event_vlm_worker.configure(config)
        return large_model_public()


@app.get("/api/network/status")
async def network_status(_: bool = Depends(auth)):
    return await run_worker(network_snapshot)


@app.get("/api/remote-access")
async def remote_access(_: bool = Depends(auth)):
    return remote_access_public()


@app.patch("/api/remote-access")
async def patch_remote_access(req: RemoteAccessPatch, _: bool = Depends(auth)):
    async with settings_lock:
        old = _remote_access_config()
        updates = req.model_dump(exclude_unset=True, exclude={"credential", "access_key_id", "access_key_secret"})
        try:
            config = RemoteAccessConfig.model_validate({**old, **updates})
        except ValidationError as exc:
            raise HTTPException(422, exc.errors(include_context=False))
        current_credential = await run_worker(store.ddns_credential)
        credential = req.credential if "credential" in req.model_fields_set else None
        if "access_key_id" in req.model_fields_set or "access_key_secret" in req.model_fields_set:
            current = current_credential if isinstance(current_credential, dict) else {}
            credential = {
                "access_key_id": req.access_key_id if req.access_key_id is not None and req.access_key_id != "" else current.get("access_key_id", ""),
                "access_key_secret": req.access_key_secret if req.access_key_secret is not None and req.access_key_secret != "" else current.get("access_key_secret", ""),
            }
        if credential is not None:
            if isinstance(credential, dict):
                if not any(credential.values()):
                    credential = None
            else:
                credential = credential.strip()
            if credential:
                await run_worker(store.set_ddns_credential, credential)
            elif not config.enabled:
                await run_worker(store.set_ddns_credential, None)
        elif config.enabled and not current_credential:
            raise HTTPException(422, "启用远程访问时必须填写 DNS 凭据")
        settings = store.get("settings", {})
        settings["remote_access"] = config.model_dump()
        store.set("settings", settings)
        await restart_ddns_task()
    return remote_access_public()


@app.post("/api/remote-access/update")
async def update_remote_access(_: bool = Depends(auth)):
    return await ddns_update_once()


@app.patch("/api/settings")
async def patch_settings(req: SettingsPatch, _: bool = Depends(auth)):
    async with settings_lock:
        old = store.get("settings")
        updates = req.model_dump(exclude_unset=True)
        try:
            s = SettingsConfig.model_validate({**old, **updates}).model_dump()
        except ValidationError as exc:
            raise HTTPException(422, exc.errors(include_context=False))
        s = _reconcile_saved_base_url(s)
        store.set("settings", s)
        manager.preview_resolution = s["preview_resolution"]
        manager.allow_software_fallback = s["allow_software_fallback"]
        codec_tuning.allow_software_fallback = s["allow_software_fallback"]
        configure_onvif_gateway(s["base_url"])
        if old.get("allow_software_fallback", False) != s["allow_software_fallback"]:
            for camera in manager.cameras.values():
                camera.pop("encode_error", None)
            for cid in list(manager.workers):
                if manager.cameras[cid].get("enabled", True):
                    await manager.workers[cid].reconnect()
            await close_peers()
        if old.get("preview_resolution", "960x540") != s["preview_resolution"]:
            manager.frames.clear()
            manager.preview_next.clear()
        return {"ok": True}


@app.get("/api/settings/export")
async def export_settings(_: bool = Depends(auth)):
    exported_settings = dict(store.get("settings") or {})
    remote = dict(exported_settings.get("remote_access") or {})
    for field in ("access_key_id", "access_key_secret"):
        remote.pop(field, None)
    exported_settings["remote_access"] = remote
    payload = {
        "cameras": [
            {
                **{
                    k: v
                    for k, v in c.items()
                    if k not in ("last_frame", "status", "last_error")
                },
                "rtsp_url": redact_url(c.get("rtsp_url", "")),
            }
            for c in store.cameras()
        ],
        "rules": store.rules(),
        "settings": exported_settings,
    }
    return Response(
        json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"),
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="aix5-config.json"'},
    )


@app.get("/api/cameras/{cid}/preview.jpg")
async def preview(cid: str, _: bool = Depends(auth)):
    # Hardware NV12 cameras have no background JPEG preview; encode the latest
    # frame only when a page actually asks for one.
    image = manager.frames.get(cid)
    if image is None:
        image = await run_worker(manager.snapshot, cid)
    if not image:
        raise HTTPException(404, "尚未收到视频帧")
    return Response(
        image,
        media_type="image/jpeg",
        headers={"Cache-Control": "no-store"},
    )


@app.post("/api/cameras/{cid}/webrtc/offer")
async def webrtc_offer(cid: str, request: Request, _: bool = Depends(auth)):
    if cid not in manager.cameras:
        raise HTTPException(404, "摄像头不存在")
    if manager.cameras[cid].get("status") != "running":
        raise HTTPException(409, "摄像头尚未在线")
    payload = await request.json()
    if not payload.get("sdp") or not payload.get("type"):
        raise HTTPException(400, "WebRTC offer 无效")
    mode = payload.get("mode", "grid")
    if mode not in ("grid", "fullscreen"):
        mode = "grid"
    try:
        return await create_offer_answer(cid, payload["sdp"], payload["type"], mode)
    except PeerLimitError as exc:
        raise HTTPException(409, str(exc))
    except Exception as exc:
        log.exception("WebRTC offer failed camera=%s", cid)
        raise HTTPException(502, "WebRTC 建立失败：" + str(exc))


async def mjpeg_gen(cid):
    last = None
    while cid in manager.cameras:
        f = manager.frames.get(cid)
        if f and f is not last:
            last = f
            yield (
                b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                + str(len(f)).encode()
                + b"\r\n\r\n"
                + f
                + b"\r\n"
            )
        await asyncio.sleep(0.04)


@app.get("/api/cameras/{cid}/mjpeg")
async def mjpeg(cid: str, _: bool = Depends(auth)):
    if cid not in manager.cameras:
        raise HTTPException(404, "摄像头不存在")
    return StreamingResponse(
        mjpeg_gen(cid), media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.websocket("/ws/preview")
async def ws_preview(ws: WebSocket):
    if not store.valid_session(ws.cookies.get("aix5_session")):
        await ws.close(code=1008)
        return
    await ws.accept()
    try:
        while True:
            await ws.send_json(
                {"cameras": [camera_view(c) for c in manager.cameras.values()]}
            )
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        pass


@app.get("/", response_class=HTMLResponse)
async def index():
    return HTMLResponse(WEB_INDEX)


def main():
    import uvicorn

    uvicorn.run(app, host=HOST, port=PORT)
