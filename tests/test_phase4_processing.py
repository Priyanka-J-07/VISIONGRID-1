"""Unit tests for Phase 4A Image Processing Filters in VisionGrid."""

import numpy as np
from core.app_controller import AppController
from processing.image_processor import ImageProcessor
from core.constants import (
    FILTER_NONE, FILTER_BRIGHTNESS, FILTER_CONTRAST, FILTER_GRAYSCALE,
    FILTER_BLUR, FILTER_SHARPEN, FILTER_EDGE, FILTER_CLAHE
)


def test_brightness_filter():
    frame = np.full((100, 100, 3), 100, dtype=np.uint8)
    out = ImageProcessor.apply_brightness(frame, 50)
    assert out.shape == (100, 100, 3)
    assert np.all(out == 150)


def test_contrast_filter():
    frame = np.full((100, 100, 3), 50, dtype=np.uint8)
    out = ImageProcessor.apply_contrast(frame, 2.0)
    assert out.shape == (100, 100, 3)
    assert np.all(out == 100)


def test_grayscale_filter():
    # Red frame
    frame = np.zeros((50, 50, 3), dtype=np.uint8)
    frame[:, :] = (255, 0, 0)
    out = ImageProcessor.apply_grayscale(frame)
    assert out.shape == (50, 50, 3)  # Returns 3-channel RGB for display pipeline
    assert np.all(out[:, :, 0] == out[:, :, 1]) and np.all(out[:, :, 1] == out[:, :, 2])


def test_blur_filter():
    frame = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
    out = ImageProcessor.apply_blur(frame, 9)
    assert out.shape == (100, 100, 3)


def test_sharpen_filter():
    frame = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
    out = ImageProcessor.apply_sharpen(frame, 1.5)
    assert out.shape == (100, 100, 3)


def test_edge_detection_filter():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    frame[25:75, 25:75] = 255
    out = ImageProcessor.apply_edge_detection(frame, 50, 150)
    assert out.shape == (100, 100, 3)
    assert np.any(out > 0)


def test_clahe_filter():
    frame = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
    out = ImageProcessor.apply_clahe(frame, 3.0, 8)
    assert out.shape == (100, 100, 3)


def test_controller_filter_pipeline_and_non_destructive():
    controller = AppController()
    original = np.full((100, 100, 3), 100, dtype=np.uint8)
    controller._process_and_update_frame(original)

    # Apply brightness filter
    controller.apply_filter(FILTER_BRIGHTNESS, {"brightness": 50})
    processed = controller.frame_state.processed_frame
    assert processed is not None
    assert np.all(processed == 150)

    # Confirm original frame was untouched
    assert np.all(controller.frame_state.original_frame == 100)

    # Reset processing
    controller.reset_processing()
    assert controller.active_filter_type == FILTER_NONE
    assert np.all(controller.frame_state.processed_frame == 100)
