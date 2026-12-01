"""Unit tests for Phase 6 Quality Heatmaps in VisionGrid."""

import os
import tempfile
import cv2
import numpy as np

from core.constants import (
    HEATMAP_BRIGHTNESS, HEATMAP_CONTRAST, HEATMAP_SHARPNESS,
    HEATMAP_NOISE, HEATMAP_EXPOSURE, HEATMAP_UNIFORMITY,
    COLORMAP_JET, COLORMAP_VIRIDIS, COLORMAP_HOT, COLORMAP_HSV
)
from core.app_controller import AppController
from segmentation.grid_manager import GridManager
from analysis.heatmap_generator import HeatmapGenerator


def test_1_heatmap_generation_brightness():
    frame = np.zeros((200, 200, 3), dtype=np.uint8)
    frame[:100, :100] = 50   # S1 dark
    frame[100:, 100:] = 220  # S4 bright
    gm = GridManager(2, 2)

    overlay, stats = HeatmapGenerator.generate_heatmap_overlay(
        frame, gm, metric_name=HEATMAP_BRIGHTNESS, palette_name=COLORMAP_JET, opacity=0.5
    )
    assert overlay.shape == frame.shape
    assert stats["metric"] == HEATMAP_BRIGHTNESS
    assert stats["cell_count"] == 4


def test_2_heatmap_generation_contrast():
    frame = np.random.randint(0, 255, (200, 200, 3), dtype=np.uint8)
    gm = GridManager(2, 2)
    overlay, stats = HeatmapGenerator.generate_heatmap_overlay(frame, gm, metric_name=HEATMAP_CONTRAST)
    assert stats["metric"] == HEATMAP_CONTRAST


def test_3_heatmap_generation_sharpness():
    frame = np.zeros((200, 200, 3), dtype=np.uint8)
    frame[:, 100:] = 255  # sharp vertical edge
    gm = GridManager(2, 2)
    overlay, stats = HeatmapGenerator.generate_heatmap_overlay(frame, gm, metric_name=HEATMAP_SHARPNESS)
    assert stats["metric"] == HEATMAP_SHARPNESS


def test_4_heatmap_generation_noise():
    frame = np.full((200, 200, 3), 128, dtype=np.uint8)
    gm = GridManager(2, 2)
    overlay, stats = HeatmapGenerator.generate_heatmap_overlay(frame, gm, metric_name=HEATMAP_NOISE)
    assert stats["metric"] == HEATMAP_NOISE


def test_5_heatmap_generation_exposure():
    frame = np.full((200, 200, 3), 10, dtype=np.uint8)
    gm = GridManager(2, 2)
    overlay, stats = HeatmapGenerator.generate_heatmap_overlay(frame, gm, metric_name=HEATMAP_EXPOSURE)
    assert stats["metric"] == HEATMAP_EXPOSURE


def test_6_heatmap_generation_uniformity():
    frame = np.full((200, 200, 3), 128, dtype=np.uint8)
    gm = GridManager(2, 2)
    overlay, stats = HeatmapGenerator.generate_heatmap_overlay(frame, gm, metric_name=HEATMAP_UNIFORMITY)
    assert stats["metric"] == HEATMAP_UNIFORMITY


def test_7_colormap_palettes():
    frame = np.zeros((200, 200, 3), dtype=np.uint8)
    gm = GridManager(2, 2)
    for pal in [COLORMAP_JET, COLORMAP_VIRIDIS, COLORMAP_HOT, COLORMAP_HSV]:
        overlay, stats = HeatmapGenerator.generate_heatmap_overlay(frame, gm, palette_name=pal)
        assert stats["palette"] == pal


def test_8_grid_presets_and_custom_grids():
    frame = np.zeros((200, 300, 3), dtype=np.uint8)
    for r, c in [(2, 2), (3, 3), (4, 4), (2, 5)]:
        gm = GridManager(r, c)
        overlay, stats = HeatmapGenerator.generate_heatmap_overlay(frame, gm)
        assert stats["cell_count"] == r * c


def test_9_non_destructive_overlay_guarantee():
    controller = AppController()
    raw = np.full((200, 200, 3), 100, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.set_heatmap_active(True)

    assert controller.frame_state.original_frame is not None
    assert np.all(controller.frame_state.original_frame == 100)


def test_10_live_camera_heatmap_update():
    controller = AppController()
    controller.set_heatmap_active(True)
    cam_frame = np.full((240, 320, 3), 120, dtype=np.uint8)
    controller._on_camera_frame(cam_frame)

    assert controller.frame_state.has_frame
    assert controller.frame_state.display_frame is not None


def test_11_video_playback_heatmap():
    with tempfile.TemporaryDirectory() as tmp_dir:
        v_path = os.path.join(tmp_dir, "heatmap_vid.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(v_path, fourcc, 10.0, (100, 100))
        for _ in range(5):
            writer.write(np.full((100, 100, 3), 50, dtype=np.uint8))
        writer.release()

        controller = AppController()
        controller.load_video(v_path)
        controller.set_heatmap_active(True)

        assert controller.frame_state.has_frame
        assert controller.is_heatmap_active

        controller.stop_video()
        controller.video_manager.close_video()


def test_12_paused_video_heatmap():
    with tempfile.TemporaryDirectory() as tmp_dir:
        v_path = os.path.join(tmp_dir, "heatmap_paused.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(v_path, fourcc, 10.0, (100, 100))
        for _ in range(5):
            writer.write(np.full((100, 100, 3), 50, dtype=np.uint8))
        writer.release()

        controller = AppController()
        controller.load_video(v_path)
        controller.pause_video()
        controller.set_heatmap_active(True)

        assert controller.frame_state.display_frame is not None
        assert not controller.video_manager.is_playing

        controller.stop_video()
        controller.video_manager.close_video()


def test_13_video_seeking_heatmap_recalculation():
    with tempfile.TemporaryDirectory() as tmp_dir:
        v_path = os.path.join(tmp_dir, "heatmap_seek.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(v_path, fourcc, 10.0, (100, 100))
        for i in range(5):
            writer.write(np.full((100, 100, 3), (i + 1) * 30, dtype=np.uint8))
        writer.release()

        controller = AppController()
        controller.load_video(v_path)
        controller.pause_video()
        controller.set_heatmap_active(True)

        controller.seek_video(3)
        assert controller.frame_state.display_frame is not None

        controller.stop_video()
        controller.video_manager.close_video()


def test_14_segment_selection_compatibility():
    controller = AppController()
    raw = np.full((300, 300, 3), 120, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.set_grid_preset("3x3")
    controller.select_segment_at_pixel(150, 150)  # S5
    controller.set_heatmap_active(True)

    assert controller.grid_manager.config.selected_cell_id == "S5"
    assert controller.is_heatmap_active


def test_15_segment_full_view_heatmap_accuracy():
    controller = AppController()
    raw = np.full((300, 300, 3), 120, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.set_grid_preset("3x3")
    controller.select_segment_at_pixel(150, 150)  # S5
    controller.set_heatmap_active(True)
    controller.enter_segment_view()

    assert controller.is_segment_view_active
    assert controller.frame_state.display_frame is not None


def test_16_metric_classification_badges():
    badge, col, desc = HeatmapGenerator.classify_metric_quality(HEATMAP_SHARPNESS, 100.0)
    assert badge == "GOOD"

    badge_p, col_p, desc_p = HeatmapGenerator.classify_metric_quality(HEATMAP_SHARPNESS, 20.0)
    assert badge_p == "POOR"

    badge_n, col_n, desc_n = HeatmapGenerator.classify_metric_quality(HEATMAP_NOISE, 5.0)
    assert badge_n == "GOOD"


def test_17_toolbar_cleanup_uniformity_button_removed():
    from ui.controls_panel import ControlsPanel
    panel = ControlsPanel()
    assert not hasattr(panel, "btn_unif")
    assert hasattr(panel, "btn_heatmaps")
    assert panel.btn_heatmaps.isEnabled()

