"""Bridge the official TROS mono2d body detector into the AIX5 loop.

The body HBM declares an NV12_SEPARATE input, which the Python HBM runtime
cannot submit directly. TROS already provides the supported DNN node and MOT
implementation, so this small localhost bridge publishes BGR frames to that
node and converts its PerceptionTargets message into AIX5 JSON detections.
"""

from __future__ import annotations

import argparse
import asyncio
import ctypes
import json
import math
import logging
from logging.handlers import RotatingFileHandler
import shlex
import os
import re
import socket
import struct
import subprocess
import sys
import threading
import time
import signal
from array import array
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

BODY_MODEL = "/opt/tros/humble/lib/mono2d_body_detection/config/multitask_body_head_face_hand_kps_960x544.hbm"
_HEADER = struct.Struct("!II")
_LENGTH = struct.Struct("!I")
_PACKET_META = struct.Struct("!HI")
BODY_RESULT_TIMEOUT = float(os.getenv("AIX5_BODY_RESULT_TIMEOUT", "10"))
BODY_SAMPLE_TIMEOUT = min(BODY_RESULT_TIMEOUT, float(os.getenv("AIX5_BODY_SAMPLE_TIMEOUT", "2")))
_BODY_PREPROCESS_EXECUTOR = ThreadPoolExecutor(
    max_workers=4, thread_name_prefix="aix5-body-preprocess"
)


class _HardwareNv12Scaler:
    """One independent RDK VPS channel for one camera."""

    def __init__(self, source_width: int, source_height: int, target_width: int = 960, target_height: int = 544):
        library = os.getenv(
            "AIX5_VPS_LIBRARY",
            str(Path(__file__).resolve().parent.parent / "native/librdk_nv12_vps.so"),
        )
        self._lib = ctypes.CDLL(library)
        self._lib.aix5_vps_open.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int]
        self._lib.aix5_vps_open.restype = ctypes.c_void_p
        self._lib.aix5_vps_scale.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
        self._lib.aix5_vps_scale.restype = ctypes.c_int
        self._lib.aix5_vps_close.argtypes = [ctypes.c_void_p]
        self._lib.aix5_vps_close.restype = None
        self.source_width, self.source_height = source_width, source_height
        self.target_width, self.target_height = target_width, target_height
        self.input_size = source_width * source_height * 3 // 2
        self.output_size = target_width * target_height * 3 // 2
        self.handle = self._lib.aix5_vps_open(source_width, source_height, target_width, target_height)
        if not self.handle:
            raise RuntimeError("RDK VPS 硬件缩放初始化失败")

    def scale(self, nv12: np.ndarray) -> np.ndarray:
        expected = (self.source_height * 3 // 2, self.source_width)
        if nv12.ndim != 2 or nv12.shape != expected:
            raise ValueError("人体检测 NV12 帧尺寸与 VPS 通道不匹配")
        output = np.empty(self.output_size, dtype=np.uint8)
        ret = self._lib.aix5_vps_scale(
            self.handle, nv12.ctypes.data_as(ctypes.c_void_p), self.input_size,
            output.ctypes.data_as(ctypes.c_void_p), self.output_size, 3000,
        )
        if ret != 0:
            raise RuntimeError(f"RDK VPS 硬件缩放失败: {ret}")
        return output.reshape((self.target_height * 3 // 2, self.target_width))

    def close(self):
        if self.handle:
            self._lib.aix5_vps_close(self.handle)
            self.handle = None


def _body_message(message):
    detections = []
    label_names = {"body": "人体", "head": "人头", "face": "人脸", "hand": "人手"}
    for target in message.targets:
        if target.type != "person":
            continue
        keypoints = []
        for point_group in target.points:
            if point_group.type != "body_kps":
                continue
            # The X5 message currently exposes 19 slots; the model contract
            # defines the first 17 as body keypoints. The final two are
            # implementation-specific auxiliary points and are not rendered.
            for index, point in enumerate(point_group.point[:17]):
                score = point_group.confidence[index] if index < len(point_group.confidence) else 0.0
                keypoints.append({"x": float(point.x), "y": float(point.y), "score": float(score)})
        for roi in target.rois:
            if roi.type not in label_names:
                continue
            detections.append(
                {
                    "label": roi.type,
                    "label_zh": label_names[roi.type],
                    # The official message uses the ROI confidence field for
                    # internal grouping and emits 0 for this model. The model
                    # has already applied its threshold; expose valid rule
                    # confidence while retaining the raw value for diagnostics.
                    "confidence": 1.0,
                    "model_confidence": float(roi.confidence),
                    "bbox": [
                        float(roi.rect.x_offset),
                        float(roi.rect.y_offset),
                        float(roi.rect.x_offset + roi.rect.width),
                        float(roi.rect.y_offset + roi.rect.height),
                    ],
                    "track_id": int(target.track_id),
                    "keypoints": keypoints if roi.type == "body" else [],
                }
            )
    return {"frame_id": message.header.frame_id, "detections": detections}


def _scale_result(result, source_width: int, source_height: int, input_width: int, input_height: int):
    """Map detector coordinates back to the original camera frame."""

    scale_x = float(source_width) / float(input_width)
    scale_y = float(source_height) / float(input_height)
    if scale_x == 1.0 and scale_y == 1.0:
        return result
    for detection in result.get("detections", []):
        x1, y1, x2, y2 = detection.get("bbox", [0, 0, 0, 0])
        detection["bbox"] = [x1 * scale_x, y1 * scale_y, x2 * scale_x, y2 * scale_y]
        for point in detection.get("keypoints", []):
            point["x"] *= scale_x
            point["y"] *= scale_y
    return result


def _prepare_body_frame(bgr: np.ndarray, input_width: int = 960, input_height: int = 544) -> bytes:
    """Resize to the HBM input dimensions and return raw BGR bytes."""

    if bgr.shape[1] != input_width or bgr.shape[0] != input_height:
        bgr = cv2.resize(bgr, (input_width, input_height), interpolation=cv2.INTER_AREA)
    return bgr.tobytes()


def _iou(first, second):
    ax1, ay1, ax2, ay2 = first
    bx1, by1, bx2, by2 = second
    ix1, iy1, ix2, iy2 = max(ax1, bx1), max(ay1, by1), min(ax2, bx2), min(ay2, by2)
    intersection = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    area_a = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    area_b = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
    union = area_a + area_b - intersection
    return intersection / union if union else 0.0


class PerCameraTracker:
    """Keep MOT identity state separate while the BPU model is shared.

    The TROS body node can emit slightly different rectangles for the same
    person on adjacent frames. Matching on IoU alone caused a stationary
    person to receive a new ID whenever the rectangle shrank or shifted a
    little. Keep a short lived track after a missed frame and match by both
    overlap and normalized center distance so detector jitter does not create
    a new identity.
    """

    def __init__(self, max_missed: int = 8):
        self.next_id = 1
        self.max_missed = max_missed
        self._tracks = {}

    @staticmethod
    def _center(box):
        return ((box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0)

    @classmethod
    def _match_score(cls, current, previous):
        overlap = _iou(current, previous)
        current_center = cls._center(current)
        previous_center = cls._center(previous)
        dx = current_center[0] - previous_center[0]
        dy = current_center[1] - previous_center[1]
        previous_diagonal = math.hypot(
            max(1.0, previous[2] - previous[0]),
            max(1.0, previous[3] - previous[1]),
        )
        center_ratio = math.hypot(dx, dy) / previous_diagonal
        # A rectangle can change size substantially while its center remains
        # stable. Reject only clearly different objects, then let the overlap
        # and center terms rank the remaining candidates.
        if overlap < 0.02 and center_ratio > 1.25:
            return None
        center_score = max(0.0, 1.0 - center_ratio)
        return overlap + 0.35 * center_score

    @staticmethod
    def _smooth(previous, current):
        # Keep the detector's current rectangle for rendering, but use a
        # lightly smoothed rectangle as the next matching anchor.
        return [
            previous[index] * 0.35 + current[index] * 0.65
            for index in range(4)
        ]

    def assign(self, detections):
        bodies = [item for item in detections if item["label"] == "body"]
        candidates = []
        for body_index, body in enumerate(bodies):
            for track_id, track in self._tracks.items():
                score = self._match_score(body["bbox"], track["bbox"])
                if score is not None:
                    candidates.append((score, body_index, track_id))
        # Greedy global ordering prevents the result order from deciding which
        # two nearby people inherit each other's IDs.
        candidates.sort(reverse=True)
        matched_bodies = set()
        matched_tracks = set()
        current = []
        for _score, body_index, track_id in candidates:
            if body_index in matched_bodies or track_id in matched_tracks:
                continue
            body = bodies[body_index]
            track = self._tracks[track_id]
            body["track_id"] = track_id
            track["bbox"] = self._smooth(track["bbox"], body["bbox"])
            track["missed"] = 0
            matched_bodies.add(body_index)
            matched_tracks.add(track_id)
            current.append((track_id, body["bbox"]))

        for body_index, body in enumerate(bodies):
            if body_index in matched_bodies:
                continue
            track_id = self.next_id
            self.next_id += 1
            self._tracks[track_id] = {"bbox": list(body["bbox"]), "missed": 0}
            body["track_id"] = track_id
            matched_tracks.add(track_id)
            current.append((track_id, body["bbox"]))

        for track_id, track in list(self._tracks.items()):
            if track_id not in matched_tracks:
                track["missed"] += 1
                if track["missed"] > self.max_missed:
                    del self._tracks[track_id]

        # Parts must attach to a body detected in this exact frame. Retained
        # tracks are only for recovering a body after a short detector gap;
        # allowing a head/face/hand to use one of those stale tracks can make
        # two visible people appear to share one ID in the overlay.
        active = list(current)
        for item in detections:
            if item["label"] == "body":
                continue
            center = self._center(item["bbox"])
            containing = [
                pair
                for pair in active
                if pair[1][0] <= center[0] <= pair[1][2]
                and pair[1][1] <= center[1] <= pair[1][3]
            ]
            if containing:
                item["track_id"] = max(
                    containing, key=lambda pair: _iou(item["bbox"], pair[1])
                )[0]
            elif active:
                item["track_id"] = min(
                    active,
                    key=lambda pair: math.hypot(
                        center[0] - self._center(pair[1])[0],
                        center[1] - self._center(pair[1])[1],
                    ),
                )[0]
            else:
                item["track_id"] = 0

        # Keep an explicit per-frame uniqueness invariant for body IDs. The
        # normal assignment above already guarantees this, but the guard
        # protects the UI if a future detector adapter supplies duplicate
        # track records or mutates a detection after matching.
        seen_body_ids = set()
        for body in bodies:
            track_id = int(body.get("track_id", 0))
            if track_id > 0 and track_id not in seen_body_ids:
                seen_body_ids.add(track_id)
                continue
            replacement = self.next_id
            self.next_id += 1
            body["track_id"] = replacement
            self._tracks[replacement] = {"bbox": list(body["bbox"]), "missed": 0}
        return detections


def _frame_id(source_id: str, sequence: int) -> str:
    """Build the identity carried through ROS and back to the caller."""

    source = str(source_id).strip()
    if not source or ":" in source or any(ord(char) < 32 for char in source):
        raise ValueError("人体检测通道 ID 无效")
    return f"{source}:{int(sequence)}"


def _encode_packet(source_id: str, sequence: int, frame: bytes, encoding: int = 0) -> bytes:
    source = str(source_id).encode("utf-8")
    if not source or len(source) > 65535:
        raise ValueError("人体检测通道 ID 过长")
    if encoding not in (0, 1, 2, 3, 4):
        raise ValueError("人体检测帧编码类型无效")
    return _PACKET_META.pack(len(source), int(sequence)) + source + bytes([encoding]) + frame


def _decode_packet(packet: bytes):
    if len(packet) < _PACKET_META.size:
        raise ValueError("人体检测请求包不完整")
    source_len, sequence = _PACKET_META.unpack_from(packet)
    start = _PACKET_META.size
    end = start + source_len
    if not source_len or end > len(packet):
        raise ValueError("人体检测请求包通道 ID 无效")
    source_id = packet[start:end].decode("utf-8")
    if end >= len(packet):
        raise ValueError("人体检测请求包缺少帧编码类型")
    return source_id, sequence, packet[end], packet[end + 1 :]


def worker_main(args):
    # ROS is installed outside the application venv. The parent starts this
    # worker from a shell which sources /opt/tros/humble/setup.bash.
    import rclpy
    from ai_msgs.msg import PerceptionTargets
    from hbm_img_msgs.msg import HbmMsg1080P
    from rclpy.node import Node
    from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

    safe_id = re.sub(r"[^A-Za-z0-9_]", "_", args.camera_id)
    topic_root = "/aix5/body/" + safe_id
    image_topic, output_topic = topic_root + "/image", topic_root + "/out"
    detector = subprocess.Popen(
        [
            "ros2", "run", "mono2d_body_detection", "mono2d_body_detection",
            "--ros-args", "-r", f"__node:=aix5_body_{safe_id}",
            "-p", "is_shared_mem_sub:=1", "-p", f"model_file_name:={args.model}",
            "-p", f"sharedmem_img_topic_name:={image_topic}",
            "-p", f"ai_msg_pub_topic_name:={output_topic}",
            # A shared detector must not carry MOT state from one camera into
            # another. Track IDs are assigned by PerCameraTracker below.
            "-p", "track_mode:=0", "-p", "model_type:=0",
        ],
        cwd="/opt/tros/humble/lib/mono2d_body_detection",
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
            start_new_session=True,
    )

    debug_path = Path("/tmp/aix5-body-bridge-" + re.sub(r"[^A-Za-z0-9_]", "_", args.camera_id) + ".log")
    def debug(message):
        try:
            with debug_path.open("a") as stream:
                stream.write(f"{time.time():.3f} {message}\n")
        except OSError:
            pass

    class BridgeNode(Node):
        def __init__(self):
            super().__init__("aix5_body_bridge_" + safe_id)
            self.publisher = self.create_publisher(
                HbmMsg1080P,
                image_topic,
                QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT, history=HistoryPolicy.KEEP_LAST),
            )
            self.connection = None
            self.send_lock = threading.Lock()
            self.index_to_frame = {}
            self.next_index = 1
            self.create_subscription(PerceptionTargets, output_topic, self.on_result, 10)

        def on_result(self, message):
            if self.connection is None:
                return
            result = _body_message(message)
            try:
                wire_index = int(result.get("frame_id", ""))
                result["frame_id"] = self.index_to_frame.pop(wire_index, result["frame_id"])
            except (TypeError, ValueError):
                pass
            payload = json.dumps(result, separators=(",", ":")).encode()
            try:
                debug(f"result frame={message.header.frame_id} targets={len(message.targets)}")
                with self.send_lock:
                    self.connection.sendall(struct.pack("!I", len(payload)) + payload)
            except OSError:
                pass

    rclpy.init()
    node = BridgeNode()
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    server.settimeout(0.2)
    # Do not announce readiness until the official node has created both its
    # image subscription and result publisher; otherwise the first frame can
    # be dropped while ROS is still loading the HBM model.
    ros_deadline = time.monotonic() + 60
    while (node.count_subscribers(image_topic) == 0 or node.count_publishers(output_topic) == 0) and time.monotonic() < ros_deadline:
        if detector.poll() is not None:
            raise RuntimeError("mono2d_body_detection 进程启动失败")
        rclpy.spin_once(node, timeout_sec=0.1)
    if node.count_subscribers(image_topic) == 0:
        raise RuntimeError("人体检测节点未订阅图像")
    debug(f"ready topic={image_topic} subscribers={node.count_subscribers(image_topic)}")
    print(f"READY {server.getsockname()[1]}", flush=True)
    connection = None
    try:
        deadline = time.monotonic() + 45
        while connection is None and time.monotonic() < deadline:
            try:
                connection, _ = server.accept()
            except socket.timeout:
                rclpy.spin_once(node, timeout_sec=0.05)
                continue
        if connection is None:
            raise RuntimeError("body bridge parent connection timeout")
        node.connection = connection
        connection.settimeout(0.02)
        # Reuse the ROS message object. On RDK X5, constructing a fresh Python
        # Image message for every 1920x1080 frame triggers a multi-second
        # allocator/serialization stall in the TROS subscriber. Reusing the
        # object follows the official publisher pattern and keeps the stream
        # at the detector's normal throughput.
        message = HbmMsg1080P()

        def recv_exact(size):
            data = bytearray()
            while len(data) < size and rclpy.ok():
                # Keep the ROS executor alive while the parent is idle or a
                # packet is arriving. A blocking socket loop plus a separate
                # rclpy.spin thread caused multi-second callback stalls on X5.
                rclpy.spin_once(node, timeout_sec=0.005)
                try:
                    chunk = connection.recv(size - len(data))
                except socket.timeout:
                    continue
                if not chunk:
                    return None
                data.extend(chunk)
            return bytes(data) if len(data) == size else None

        while rclpy.ok():
            debug("waiting")
            data = recv_exact(4)
            debug(f"header bytes={len(data)}")
            if not data:
                break
            length = struct.unpack("!I", data)[0]
            packet = recv_exact(length)
            if packet is None:
                return
            source_id, sequence, encoding, frame = _decode_packet(packet)
            if encoding == 2:
                if len(frame) < 8:
                    raise ValueError("人体检测 NV12 帧缺少尺寸")
                width, height = struct.unpack("!II", frame[:8])
                frame = frame[8:]
                expected = width * height * 3 // 2
                if width < 16 or height < 16 or len(frame) != expected:
                    raise ValueError("人体检测 NV12 帧长度无效")
                image = np.frombuffer(frame, np.uint8).reshape((height * 3 // 2, width))
                image_encoding = "nv12"
                image_height, image_width, image_step = height, width, width
            elif encoding == 1:
                expected = 960 * 544 * 3
                if len(frame) != expected:
                    raise ValueError("人体检测原始帧长度无效")
                image = np.frombuffer(frame, np.uint8).reshape((544, 960, 3))
                image_encoding = "bgr8"
                image_height, image_width, image_step = 544, 960, 960 * 3
            else:
                image = cv2.imdecode(np.frombuffer(frame, np.uint8), cv2.IMREAD_COLOR)
                image_encoding = "bgr8"
                image_height, image_width, image_step = image.shape[0], image.shape[1], image.shape[1] * 3 if image is not None else 0
            if image is None:
                continue
            frame_id = _frame_id(source_id, sequence)
            wire_index = node.next_index
            node.next_index = 1 if wire_index >= 2_000_000_000 else wire_index + 1
            node.index_to_frame[wire_index] = frame_id
            if len(node.index_to_frame) > 256:
                node.index_to_frame.pop(next(iter(node.index_to_frame)))
            debug(f"input frame={frame_id} index={wire_index} shape={image.shape}")
            message.index = wire_index
            stamp = node.get_clock().now().to_msg()
            message.time_stamp = stamp
            message.height, message.width = image_height, image_width
            encoded = (image_encoding + "\0").encode("ascii")[:12]
            message.encoding[:] = array("B", encoded.ljust(12, b"\0"))
            message.step = image_step
            raw = image.tobytes()
            message.data_size = len(raw)
            message.data[: len(raw)] = array("B", raw)
            node.publisher.publish(message)
    finally:
        if connection is not None:
            connection.close()
        server.close()
        node.destroy_node()
        rclpy.shutdown()
        try:
            os.killpg(detector.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            detector.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(detector.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            detector.wait()


class BodyInferenceBridge:
    """Async client for one official TROS body detector + MOT process."""

    def __init__(self, camera_id: str, model: str = BODY_MODEL):
        self.camera_id = camera_id
        self.model = model
        self.process = None
        self.detector = None
        self._log_tasks = []
        self._log_handler = None
        self._failure_reason = None
        self._last_result_at = None
        self.results_received = 0
        self.sample_retries = 0
        self._close_lock = asyncio.Lock()
        self.reader = None
        self.writer = None
        self.sequence = {}
        self._write_lock = asyncio.Lock()
        self._reader_task = None
        self._waiters = {}
        self._pending = {}
        self._trackers = {}
        self._scalers = {}
        self._closed = False

    def is_alive(self) -> bool:
        return bool(
            not self._closed and not self._failure_reason
            and self.process is not None and self.process.returncode is None
            and self.detector is not None and self.detector.returncode is None
            and self.writer is not None and not self.writer.is_closing()
            and self._reader_task is not None and not self._reader_task.done()
        )

    def snapshot(self):
        return {"alive": self.is_alive(), "error": self._failure_reason,
                "bridge_pid": self.process.pid if self.process else None,
                "detector_pid": self.detector.pid if self.detector else None,
                "results_received": self.results_received,
                "sample_retries": self.sample_retries,
                "last_result_age_ms": round((time.monotonic() - self._last_result_at) * 1000)
                    if self._last_result_at is not None else None}

    def _fail(self, reason):
        self._failure_reason = reason
        for waiter in list(self._waiters.values()):
            if not waiter.done():
                waiter.set_exception(RuntimeError(reason))
        self._waiters.clear()

    def _request_timed_out(self, frame_id, started):
        self._waiters.pop(frame_id, None)
        # A single best-effort sample may be lost. Restart the shared pair
        # only if no valid detector result arrived throughout this request.
        if self._last_result_at is None or self._last_result_at <= started:
            self._fail("人体检测结果流中断，正在重建检测进程")

    async def _drain_log(self, stream, source):
        while line := await stream.readline():
            text = line.decode("utf-8", "replace").rstrip()
            if text.startswith(("publish index=", "result index=")) and not any(x in text for x in ("unmapped", "invalid")):
                continue
            if self._log_handler:
                self._log_handler.emit(logging.LogRecord(
                    "aix5.body", logging.INFO, __file__, 0,
                    "%s: %s", (source, text[:4096]), None))

    async def start(self):
        root = Path(__file__).resolve().parent.parent
        log_dir = Path(os.getenv("AIX5_DATA_DIR", "./data"))
        log_dir.mkdir(parents=True, exist_ok=True)
        self._log_handler = RotatingFileHandler(log_dir / "body-runtime.log", maxBytes=2*1024*1024, backupCount=2)
        self._log_handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
        env = {**os.environ, "RMW_IMPLEMENTATION": "rmw_fastrtps_cpp",
               "FASTRTPS_DEFAULT_PROFILES_FILE": "/opt/tros/humble/lib/hobot_shm/config/shm_fastdds.xml",
               "RMW_FASTRTPS_USE_QOS_FROM_XML": "1", "ROS_DISABLE_LOANED_MESSAGES": "0"}
        setup = "source /opt/tros/humble/setup.bash && exec "
        detector_args = [
            "/opt/tros/humble/lib/mono2d_body_detection/mono2d_body_detection", "--ros-args",
            "-r", "__node:=aix5_body_shared", "-p", "is_shared_mem_sub:=1",
            "-p", "sharedmem_img_topic_name:=/aix5/body/shared/image",
            "-p", f"model_file_name:={self.model}",
            "-p", "ai_msg_pub_topic_name:=/aix5/body/shared/out",
            "-p", "track_mode:=0", "-p", "model_type:=0", "--log-level", "warn",
        ]
        try:
            # Own both actual executables. A ros2 launcher/shell remaining
            # alive is not evidence that its detector child is healthy.
            self.detector = await asyncio.create_subprocess_exec(
                "bash", "-c", setup + shlex.join(detector_args), env=env,
                start_new_session=True, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
            self._log_tasks.append(asyncio.create_task(self._drain_log(self.detector.stdout, "detector")))
            self.process = await asyncio.create_subprocess_exec(
                "bash", "-c", setup + shlex.quote(str(root / "native/rdk_body_bridge")), env=env,
                start_new_session=True, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
            self._log_tasks.append(asyncio.create_task(self._drain_log(self.process.stderr, "bridge")))
            async def ready():
                while True:
                    if self.detector.returncode is not None:
                        raise RuntimeError("人体检测进程启动失败，请查看 body-runtime.log")
                    try:
                        line = await asyncio.wait_for(self.process.stdout.readline(), 0.5)
                    except asyncio.TimeoutError:
                        continue
                    if not line:
                        raise RuntimeError("人体检测桥接进程启动失败")
                    if line.startswith(b"READY "):
                        return int(line.split()[1])
            port = await asyncio.wait_for(ready(), 60)
            self._log_tasks.append(asyncio.create_task(self._drain_log(self.process.stdout, "bridge")))
            self.reader, self.writer = await asyncio.wait_for(asyncio.open_connection("127.0.0.1", port), 10)
            self._closed = False
            self._failure_reason = None
            self._last_result_at = time.monotonic()
            self._reader_task = asyncio.create_task(self._read_results())
        except BaseException:
            await self.close()
            raise

    async def _read_results(self):
        try:
            while self.reader is not None:
                header = await self.reader.readexactly(_LENGTH.size)
                length, = _LENGTH.unpack(header)
                if length <= 0 or length > 32 * 1024 * 1024:
                    raise RuntimeError("人体检测结果包长度无效")
                result = json.loads((await self.reader.readexactly(length)).decode("utf-8"))
                frame_id = str(result.get("frame_id", ""))
                if not frame_id:
                    continue
                waiter = self._waiters.pop(frame_id, None)
                if result.get("error"):
                    if waiter is not None and not waiter.done():
                        waiter.set_exception(RuntimeError(result["error"]))
                    continue
                self._last_result_at = time.monotonic()
                self.results_received += 1
                if waiter is not None and not waiter.done():
                    waiter.set_result(result)
                # Expired results belong to a past sequence and must not be
                # attached to another camera or retained indefinitely.
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            if not self._closed:
                self._fail("人体检测结果通道异常: " + (str(exc) or type(exc).__name__))

    async def infer(self, bgr: np.ndarray, source_id: str, jpeg: bytes | None = None) -> dict:
        started = time.monotonic()
        if self.writer is None:
            raise RuntimeError("人体检测桥接进程未连接")
        sequence = self.sequence.get(source_id, 0) + 1
        self.sequence[source_id] = sequence
        frame_id = _frame_id(source_id, sequence)
        input_width, input_height = 960, 544
        original_height, original_width = bgr.shape[:2]
        preprocess_started = time.monotonic()
        if jpeg is None:
            loop = asyncio.get_running_loop()
            raw_bgr = await loop.run_in_executor(
                _BODY_PREPROCESS_EXECUTOR,
                _prepare_body_frame,
                bgr,
                input_width,
                input_height,
            )
            frame_encoding = 1
        else:
            raw_bgr = jpeg
            frame_encoding = 0
        preprocess_ms = (time.monotonic() - preprocess_started) * 1000
        loop = asyncio.get_running_loop()
        result = self._pending.pop(frame_id, None)
        if result is None:
            waiter = loop.create_future()
            self._waiters[frame_id] = waiter
            payload = _encode_packet(source_id, sequence, raw_bgr, frame_encoding)
            send_started = time.monotonic()
            try:
                async with self._write_lock:
                    self.writer.write(struct.pack("!I", len(payload)) + payload)
                    await self.writer.drain()
                send_ms = (time.monotonic() - send_started) * 1000
                wait_started = time.monotonic()
                result = await asyncio.wait_for(waiter, BODY_RESULT_TIMEOUT)
                wait_ms = (time.monotonic() - wait_started) * 1000
            except asyncio.TimeoutError as exc:
                self._request_timed_out(frame_id, started)
                raise TimeoutError(f"人体检测推理超时 frame_id={frame_id}") from exc
        else:
            send_ms = 0.0
            wait_ms = 0.0
        # This is the end-to-end bridge latency (JPEG encode, ROS transport,
        # BPU inference, post-processing, and result transport).
        result["latency_ms"] = (time.monotonic() - started) * 1000
        result["preprocess_ms"] = round(preprocess_ms, 2)
        result["send_ms"] = round(send_ms, 2)
        result["wait_ms"] = round(wait_ms, 2)
        _scale_result(result, original_width, original_height, input_width, input_height)
        tracker = self._trackers.setdefault(source_id, PerCameraTracker())
        tracker.assign(result.get("detections", []))
        return result

    async def infer_nv12(self, nv12: np.ndarray, source_id: str, native_fd: int | None = None) -> dict:
        """Submit the camera's hardware-decoded NV12 frame directly to TROS."""

        if nv12.ndim != 2 or nv12.shape[0] % 3 != 0:
            raise ValueError("人体检测 NV12 帧尺寸无效")
        if native_fd is None or int(native_fd) < 0:
            # A capture worker may be between stop and restart while its last
            # NV12 array is still cached. Do not send an invalid owner fd to
            # native; that used to terminate the shared bridge process.
            raise RuntimeError("人体检测等待硬件采集共享内存就绪")
        height = nv12.shape[0] * 2 // 3
        width = nv12.shape[1]
        started = time.monotonic()
        source_height, source_width = height, width
        target_height, target_width = height, width
        preprocess_ms = 0.0
        send_ms = 0.0
        loop = asyncio.get_running_loop()
        deadline = started + BODY_RESULT_TIMEOUT
        frame_id = ""
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                self._request_timed_out(frame_id, started)
                raise TimeoutError(f"人体检测推理超时 frame_id={frame_id}")
            sequence = self.sequence.get(source_id, 0) + 1
            self.sequence[source_id] = sequence
            frame_id = _frame_id(source_id, sequence)
            payload = _encode_packet(source_id, sequence, struct.pack("!II", os.getpid(), native_fd), encoding=4)
            waiter = loop.create_future()
            self._waiters[frame_id] = waiter
            send_started = time.monotonic()
            try:
                async with self._write_lock:
                    self.writer.write(struct.pack("!I", len(payload)) + payload)
                    # Control packets are tiny. Keep drain's fast path inline;
                    # scheduling another task here adds a full event-loop turn
                    # under concurrent WebRTC load before waiting for results.
                    await self.writer.drain()
                send_ms += (time.monotonic() - send_started) * 1000
                remaining = deadline - time.monotonic()
                result = await asyncio.wait_for(waiter, min(BODY_SAMPLE_TIMEOUT, max(0, remaining)))
                break
            except asyncio.TimeoutError:
                # SensorDataQoS intentionally drops individual samples under
                # load. Retry using the latest capture slot with a NEW frame
                # identity instead of holding this camera for ten seconds.
                self.sample_retries += 1
                if not self.is_alive():
                    raise RuntimeError(self._failure_reason or "人体检测进程已退出")
            finally:
                self._waiters.pop(frame_id, None)
                if not waiter.done():
                    waiter.cancel()
        wait_ms = (time.monotonic() - started) * 1000 - send_ms
        result["latency_ms"] = (time.monotonic() - started) * 1000
        result["preprocess_ms"] = round(preprocess_ms, 2)
        result["send_ms"] = round(send_ms, 2)
        result["wait_ms"] = round(wait_ms, 2)
        tracker = self._trackers.setdefault(source_id, PerCameraTracker())
        tracker.assign(result.get("detections", []))
        _scale_result(result, source_width, source_height, target_width, target_height)
        return result

    async def close(self):
        async with self._close_lock:
            self._closed = True
            self._fail("人体检测桥接进程已关闭")
            if self._reader_task is not None:
                self._reader_task.cancel()
                await asyncio.gather(self._reader_task, return_exceptions=True)
                self._reader_task = None
            if self.writer is not None:
                self.writer.close()
                try:
                    await asyncio.wait_for(self.writer.wait_closed(), 2)
                except (OSError, asyncio.TimeoutError):
                    pass
            processes = [p for p in (self.process, self.detector) if p is not None]
            for process in processes:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
            async def reap(process):
                try:
                    await asyncio.wait_for(process.wait(), 3)
                except asyncio.TimeoutError:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    await process.wait()
            await asyncio.gather(*(reap(p) for p in processes))
            for task in self._log_tasks:
                task.cancel()
            await asyncio.gather(*self._log_tasks, return_exceptions=True)
            self._log_tasks.clear()
            if self._log_handler:
                self._log_handler.close()
                self._log_handler = None
            self._pending.clear()
            self._trackers.clear()
            for scaler in self._scalers.values():
                scaler.close()
            self._scalers.clear()
            self.writer = self.reader = self.process = self.detector = None


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--camera-id", default="body")
    parser.add_argument("--model", default=BODY_MODEL)
    args = parser.parse_args()
    if args.worker:
        worker_main(args)
