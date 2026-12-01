"""Unit tests for Phase 5 Expansion Image Quality Enhancement & Research Analysis in VisionGrid."""

import os
import tempfile
import cv2
import numpy as np

from core.constants import (
    FILTER_DENOISE, FILTER_GAMMA, FILTER_AUTO_EXPOSURE, FILTER_WHITE_BALANCE, FILTER_UPSCALE,
    PRESET_ORIGINAL, PRESET_WEBCAM, PRESET_LOW_LIGHT, PRESET_DETAIL,
    PRESET_NOISE_REDUCTION, PRESET_HIGH_CONTRAST, VIEW_ENHANCED, VIEW_ORIGINAL
)
from core.app_controller import AppController
from processing.image_processor import ImageProcessor
from analysis.quality_metrics import QualityMetrics
from analysis.uniformity_analyzer import UniformityAnalyzer


def test_1_brightness_enhancement():
    frame = np.full((100, 100, 3), 100, dtype=np.uint8)
    enhanced = ImageProcessor.apply_brightness(frame, 30)
    assert np.all(enhanced == 130)


def test_2_contrast_enhancement():
    frame = np.full((100, 100, 3), 100, dtype=np.uint8)
    enhanced = ImageProcessor.apply_contrast(frame, 1.5)
    assert np.all(enhanced == 150)


def test_3_gamma_correction():
    frame = np.full((100, 100, 3), 100, dtype=np.uint8)
    enhanced = ImageProcessor.apply_gamma(frame, 1.5)
    assert np.mean(enhanced) > 100


def test_4_denoising():
    clean = np.full((100, 100, 3), 128, dtype=np.uint8)
    noisy = clean.copy()
    noise = np.random.randint(-20, 20, (100, 100, 3), dtype=np.int16)
    noisy = np.clip(noisy.astype(np.int16) + noise, 0, 255).astype(np.uint8)

    denoised = ImageProcessor.apply_denoise(noisy, strength=30)
    assert QualityMetrics.calculate_noise(denoised)["level"] < QualityMetrics.calculate_noise(noisy)["level"]


def test_5_unsharp_mask_sharpening():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    frame[:, 50:] = 200
    blurry = cv2.GaussianBlur(frame, (9, 9), 0)
    sharpened = ImageProcessor.apply_sharpen(blurry, amount=1.5)
    assert QualityMetrics.calculate_sharpness(sharpened)["score"] > QualityMetrics.calculate_sharpness(blurry)["score"]


def test_6_clahe_enhancement():
    frame = np.full((100, 100, 3), 128, dtype=np.uint8)
    frame[:50, :50] = 50
    enhanced = ImageProcessor.apply_clahe(frame, clip_limit=3.0)
    assert enhanced.shape == frame.shape


def test_7_auto_exposure_correction():
    dark_frame = np.full((100, 100, 3), 15, dtype=np.uint8)
    enhanced = ImageProcessor.apply_auto_exposure(dark_frame)
    assert np.mean(enhanced) >= np.mean(dark_frame)


def test_8_image_upscaling():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    upscaled = ImageProcessor.apply_upscale(frame, scale=1.5)
    assert upscaled.shape == (150, 150, 3)


def test_9_research_preset_webcam():
    raw = np.full((100, 100, 3), 90, dtype=np.uint8)
    enhanced = ImageProcessor.apply_preset(raw, PRESET_WEBCAM)
    assert enhanced.shape == raw.shape
    assert not np.array_equal(raw, enhanced)


def test_10_original_frame_preservation():
    controller = AppController()
    raw = np.full((100, 100, 3), 80, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.apply_preset(PRESET_WEBCAM)

    assert controller.frame_state.original_frame is not None
    assert np.all(controller.frame_state.original_frame == 80)


def test_11_processed_frame_generation():
    controller = AppController()
    raw = np.full((100, 100, 3), 80, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.apply_preset(PRESET_WEBCAM)

    assert controller.frame_state.processed_frame is not None
    assert not np.array_equal(controller.frame_state.original_frame, controller.frame_state.processed_frame)


def test_12_reset_enhancement():
    controller = AppController()
    raw = np.full((100, 100, 3), 80, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.apply_preset(PRESET_WEBCAM)
    controller.reset_processing()

    assert controller.active_preset_name == PRESET_ORIGINAL
    assert np.array_equal(controller.frame_state.original_frame, controller.frame_state.processed_frame)


def test_13_before_after_comparison_state():
    controller = AppController()
    raw = np.full((100, 100, 3), 80, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.apply_preset(PRESET_WEBCAM)

    controller.set_view_mode(VIEW_ORIGINAL)
    assert controller.current_view_mode == VIEW_ORIGINAL

    controller.set_view_mode(VIEW_ENHANCED)
    assert controller.current_view_mode == VIEW_ENHANCED


def test_14_live_camera_enhancement_pipeline():
    controller = AppController()
    controller.apply_preset(PRESET_WEBCAM)

    cam_frame = np.full((200, 200, 3), 100, dtype=np.uint8)
    controller._on_camera_frame(cam_frame)

    assert controller.frame_state.has_frame
    assert not np.array_equal(controller.frame_state.original_frame, controller.frame_state.processed_frame)


def test_15_uploaded_video_enhancement():
    with tempfile.TemporaryDirectory() as tmp_dir:
        video_path = os.path.join(tmp_dir, "test_enh_vid.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(video_path, fourcc, 10.0, (100, 100))
        for _ in range(5):
            writer.write(np.full((100, 100, 3), 50, dtype=np.uint8))
        writer.release()

        controller = AppController()
        controller.load_video(video_path)
        controller.apply_preset(PRESET_WEBCAM)

        assert controller.frame_state.has_frame
        assert not np.array_equal(controller.frame_state.original_frame, controller.frame_state.processed_frame)

        controller.stop_video()
        controller.video_manager.close_video()


def test_16_paused_video_enhancement():
    with tempfile.TemporaryDirectory() as tmp_dir:
        video_path = os.path.join(tmp_dir, "test_paused_vid.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(video_path, fourcc, 10.0, (100, 100))
        for _ in range(5):
            writer.write(np.full((100, 100, 3), 50, dtype=np.uint8))
        writer.release()

        controller = AppController()
        controller.load_video(video_path)
        controller.pause_video()
        controller.apply_preset(PRESET_WEBCAM)

        assert controller.frame_state.has_frame
        assert not controller.video_manager.is_playing

        controller.stop_video()
        controller.video_manager.close_video()



def test_17_seeking_timeline_enhancement():
    with tempfile.TemporaryDirectory() as tmp_dir:
        video_path = os.path.join(tmp_dir, "test_seek_vid.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(video_path, fourcc, 10.0, (100, 100))
        for i in range(5):
            writer.write(np.full((100, 100, 3), (i + 1) * 30, dtype=np.uint8))
        writer.release()

        controller = AppController()
        controller.load_video(video_path)
        controller.pause_video()
        controller.apply_preset(PRESET_WEBCAM)

        controller.seek_video(2)
        assert controller.frame_state.has_frame

        controller.stop_video()
        controller.video_manager.close_video()


def test_18_segment_enhancement():
    controller = AppController()
    raw = np.full((200, 200, 3), 100, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.set_grid_preset("2x2")
    controller.select_segment_at_pixel(50, 50)  # S1

    controller.apply_preset(PRESET_WEBCAM)
    roi = controller.get_selected_segment_roi()
    assert roi is not None and roi.shape == (100, 100, 3)


def test_19_segment_roi_accuracy():
    controller = AppController()
    raw = np.zeros((200, 200, 3), dtype=np.uint8)
    raw[:100, :100] = 50   # S1
    raw[:100, 100:] = 200  # S2
    controller._process_and_update_frame(raw)
    controller.set_grid_preset("2x2")

    controller.select_segment_at_pixel(50, 50)  # S1
    roi1 = controller.get_selected_segment_roi()

    controller.select_segment_at_pixel(150, 50)  # S2
    roi2 = controller.get_selected_segment_roi()

    assert np.mean(roi1) != np.mean(roi2)


def test_20_segment_full_view_enhancement():
    controller = AppController()
    raw = np.full((200, 200, 3), 100, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.set_grid_preset("2x2")
    controller.select_segment_at_pixel(50, 50)  # S1
    controller.enter_segment_view()
    controller.apply_preset(PRESET_WEBCAM)

    assert controller.is_segment_view_active
    assert controller.frame_state.display_frame is not None


def test_21_quality_metrics_before_enhancement():
    raw = np.full((100, 100, 3), 60, dtype=np.uint8)
    metrics_orig = UniformityAnalyzer.analyze_full_frame(raw)
    assert metrics_orig["brightness"]["mean"] == 60.0


def test_22_quality_metrics_after_enhancement():
    raw = np.full((100, 100, 3), 60, dtype=np.uint8)
    enh = ImageProcessor.apply_preset(raw, PRESET_WEBCAM)
    metrics_enh = UniformityAnalyzer.analyze_full_frame(enh)
    assert metrics_enh["brightness"]["mean"] != 60.0


def test_23_non_destructive_architecture_guarantee():
    controller = AppController()
    raw = np.full((100, 100, 3), 120, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.apply_preset(PRESET_LOW_LIGHT)

    assert controller.frame_state.original_frame is not None
    assert np.all(controller.frame_state.original_frame == 120)


def test_24_application_startup():
    controller = AppController()
    assert controller.current_mode == "FULL_VIEW"
    assert controller.active_preset_name == PRESET_ORIGINAL
