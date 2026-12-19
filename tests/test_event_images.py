"""Verify event JPEGs stay clean for VLM input and external overlays."""

import cv2
import numpy as np
import pytest

from aix5_ai.event_images import make_event_snapshot


def decode(jpeg):
    assert jpeg.startswith(b"\xff\xd8")
    image = cv2.imdecode(np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR)
    assert image is not None
    return image


def red_pixels(image):
    b, g, r = np.moveaxis(image.astype(np.int16), -1, 0)
    return (r > 150) & (r - g > 50) & (r - b > 50)


def test_event_jpeg_excludes_detection_annotations_without_mutating_inference_frame():
    frame = np.full((180, 320, 3), 128, dtype=np.uint8)
    original = frame.copy()
    boxes = [[20, 30, 110, 150], [170, 45, 290, 140]]
    result = decode(make_event_snapshot(frame, [{"bbox": box} for box in boxes]))
    assert result.shape == frame.shape  # Small inputs are not enlarged.
    assert not red_pixels(result).any()
    np.testing.assert_array_equal(frame, original)


def test_event_snapshot_keeps_resize_without_drawing_boxes():
    frame = np.full((1080, 1920, 3), 128, dtype=np.uint8)
    result = decode(make_event_snapshot(frame, [{"bbox": [200, 160, 1000, 880]}]))
    assert result.shape == (540, 960, 3)
    assert not red_pixels(result).any()
    assert np.all(frame == 128)


@pytest.mark.parametrize("detections", [[], None, [{"bbox": [0, 0, 0, 0]}]])
def test_empty_or_absence_detections_keep_clean_image(detections):
    frame = np.full((100, 160, 3), 128, dtype=np.uint8)
    result = decode(make_event_snapshot(frame, detections))
    assert not red_pixels(result).any()
    np.testing.assert_array_equal(result, frame)
def test_invalid_detections_do_not_change_clean_image():
    frame = np.full((100, 160, 3), 128, dtype=np.uint8)
    invalid = [
        None,
        "not a detection",
        {},
        {"bbox": None},
        {"bbox": "1234"},
        {"bbox": [1, 2, 3]},
        {"bbox": [1, 2, 3, 4, 5]},
        {"bbox": ["bad", 2, 30, 40]},
        {"bbox": [float("nan"), 2, 30, 40]},
        {"bbox": [1, 2, float("inf"), 40]},
    ]
    result = decode(make_event_snapshot(frame, invalid))
    np.testing.assert_array_equal(result, frame)


def test_partially_offscreen_detections_do_not_add_annotations():
    frame = np.full((100, 160, 3), 128, dtype=np.uint8)
    result = decode(make_event_snapshot(frame, [{"bbox": [-30, -40, 90, 70]}]))
    assert not red_pixels(result).any()
    np.testing.assert_array_equal(result, frame)
