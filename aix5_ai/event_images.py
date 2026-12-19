"""Encode clean event screenshots for persistence and VLM input."""

from __future__ import annotations

import cv2


def make_event_snapshot(bgr, detections=None, max_width=960):
    """Encode the inference frame without drawing detection annotations.

    ``detections`` remains an accepted argument for callers that use the old
    function signature. Detection metadata is persisted alongside the event
    and rendered by the web page, keeping the JPEG suitable for VLM input.
    """
    if bgr is None or bgr.ndim != 3 or bgr.shape[2] != 3 or not bgr.size:
        return None
    height, width = bgr.shape[:2]
    if width > max_width:
        output_width = max_width
        output_height = max(1, round(height * output_width / width))
        canvas = cv2.resize(
            bgr, (output_width, output_height), interpolation=cv2.INTER_AREA
        )
    else:
        canvas = bgr.copy()
        output_height, output_width = height, width
    ok, encoded = cv2.imencode(".jpg", canvas, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
    return encoded.tobytes() if ok else None
