"""Unit tests for Phase 5 Measurable Image Uniformity & Quality Analysis in VisionGrid."""

import os
import tempfile
import cv2
import numpy as np
from core.app_controller import AppController
from analysis.quality_metrics import QualityMetrics
from analysis.uniformity_analyzer import UniformityAnalyzer
from segmentation.grid_manager import GridManager


def test_brightness_calculation():
    frame = np.full((100, 100, 3), 120, dtype=np.uint8)
    res = QualityMetrics.calculate_brightness(frame)
    assert res["mean"] == 120.0
    assert res["status"] == "Normal"


def test_contrast_calculation():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    frame[:50, :] = 200
    res = QualityMetrics.calculate_contrast(frame)
    assert res["rms"] > 0
    assert res["min"] == 0 and res["max"] == 200


def test_sharpness_calculation():
    # Synthetic sharp edge frame vs blurry frame
    sharp_frame = np.zeros((100, 100, 3), dtype=np.uint8)
    sharp_frame[:, 50:] = 255
    res_sharp = QualityMetrics.calculate_sharpness(sharp_frame)

    blurry_frame = cv2.GaussianBlur(sharp_frame, (15, 15), 0)
    res_blur = QualityMetrics.calculate_sharpness(blurry_frame)

    assert res_sharp["score"] > res_blur["score"]


def test_noise_calculation():
    clean = np.full((100, 100, 3), 128, dtype=np.uint8)
    res_clean = QualityMetrics.calculate_noise(clean)
    assert res_clean["level"] == 0.0

    noisy = clean.copy()
    noise = np.random.randint(-30, 30, (100, 100, 3), dtype=np.int16)
    noisy = np.clip(noisy.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    res_noisy = QualityMetrics.calculate_noise(noisy)
    assert res_noisy["level"] > 0.0


def test_exposure_calculation():
    dark_frame = np.full((100, 100, 3), 5, dtype=np.uint8)
    res_dark = QualityMetrics.calculate_exposure(dark_frame)
    assert res_dark["underexposed_pct"] == 100.0
    assert res_dark["status"] == "Underexposed"

    bright_frame = np.full((100, 100, 3), 250, dtype=np.uint8)
    res_bright = QualityMetrics.calculate_exposure(bright_frame)
    assert res_bright["overexposed_pct"] == 100.0
    assert res_bright["status"] == "Overexposed"


def test_uniformity_calculation():
    uniform_brightnesses = [100.0, 100.0, 100.0, 100.0]
    res_u = QualityMetrics.calculate_uniformity(uniform_brightnesses)
    assert res_u["score"] == 100.0
    assert res_u["status"] == "High Uniformity"

    non_uniform = [20.0, 200.0, 10.0, 220.0]
    res_nu = QualityMetrics.calculate_uniformity(non_uniform)
    assert res_nu["score"] < 50.0


def test_whole_image_and_per_segment_analysis():
    gm = GridManager(2, 2)
    frame = np.zeros((200, 200, 3), dtype=np.uint8)
    # Top-left cell S1 dark, bottom-right S4 bright
    frame[:100, :100] = 50
    frame[100:, 100:] = 200

    full_res = UniformityAnalyzer.analyze_full_frame(frame)
    assert "brightness" in full_res and "contrast" in full_res

    grid_res = UniformityAnalyzer.analyze_grid_segments(frame, gm, selected_cell_id="S1")
    assert len(grid_res["per_segment"]) == 4
    assert "S1" in grid_res["per_segment"] and "S4" in grid_res["per_segment"]
    assert grid_res["selected_segment"]["cell_id"] == "S1"
    assert grid_res["selected_segment"]["brightness"]["mean"] == 50.0


def test_app_controller_quality_analysis_non_destructive():
    controller = AppController()
    raw = np.full((300, 300, 3), 150, dtype=np.uint8)
    controller.load_image_from_array(raw) if hasattr(controller, "load_image_from_array") else controller._process_and_update_frame(raw)

    controller.set_grid_preset("3x3")
    controller.select_segment_at_pixel(150, 150)  # S5

    glob, sel, unif, comp = controller.run_quality_analysis()
    assert glob["brightness"]["mean"] == 150.0
    assert sel["cell_id"] == "S5"
    assert sel["brightness"]["mean"] == 150.0

    # Ensure original frame remains untouched
    assert np.all(controller.frame_state.original_frame == 150)


def test_video_and_seeking_quality_analysis():
    with tempfile.TemporaryDirectory() as tmp_dir:
        video_path = os.path.join(tmp_dir, "analysis_video.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(video_path, fourcc, 10.0, (200, 200))
        for i in range(10):
            f = np.full((200, 200, 3), (i + 1) * 20, dtype=np.uint8)
            writer.write(f)
        writer.release()

        controller = AppController()
        controller.load_video(video_path)
        controller.pause_video()

        # Frame 0 analysis
        controller.seek_video(0)
        glob0, _, _, _ = controller.run_quality_analysis()
        assert glob0["brightness"]["mean"] > 0

        # Frame 5 analysis (brighter frame)
        controller.seek_video(5)
        glob5, _, _, _ = controller.run_quality_analysis()
        assert glob5["brightness"]["mean"] > glob0["brightness"]["mean"]

        controller.stop_video()
        controller.video_manager.close_video()


