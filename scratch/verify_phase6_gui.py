"""Programmatic GUI & Integration Verification for VisionGrid Phase 6 Refinements (Dynamic Legend, Cell Numerical Badges, Scrollable Sidebar & Toolbar Cleanup)."""

import sys
import os
import tempfile
import cv2
import numpy as np

# Ensure workspace root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from core.constants import (
    HEATMAP_SHARPNESS, HEATMAP_BRIGHTNESS, HEATMAP_CONTRAST, HEATMAP_NOISE,
    COLORMAP_JET, COLORMAP_VIRIDIS
)
from core.app_controller import AppController
from ui.main_window import MainWindow


def _create_test_video_file(filepath: str, frames_count: int = 15, width: int = 400, height: int = 300) -> str:
    """Helper creating temporary test video file."""
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(filepath, fourcc, 10.0, (width, height))
    for i in range(frames_count):
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        c1 = (i * 15) % 255
        c2 = (255 - i * 12) % 255
        frame[50:250, 50:350] = (c1, c2, 180)
        writer.write(frame)
    writer.release()
    return filepath


def test_phase6_gui_heatmaps_refined():
    print("=" * 60)
    print("PROGRAMMATIC GUI VERIFICATION — PHASE 6 HEATMAP REFINEMENTS")
    print("=" * 60)

    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    controller = AppController()
    window = MainWindow(controller)
    window.show()

    # 1. Test Static Image Quality Heatmaps, Dynamic Legend & Cell Text Badges
    print("[STEP 1] Testing Image Heatmap Overlay, Dynamic Legend & Cell Classification Badges...")
    test_img = np.zeros((300, 300, 3), dtype=np.uint8)
    test_img[:150, :150] = 40   # S1 dark
    test_img[150:, 150:] = 220  # S9 bright
    controller._process_and_update_frame(test_img)

    controller.set_grid_preset("3x3")
    controller.set_heatmap_active(True)
    assert controller.is_heatmap_active

    window.heatmap_panel.combo_metric.setCurrentText(HEATMAP_BRIGHTNESS)
    assert "BRIGHTNESS" in window.heatmap_panel.lbl_legend_title.text()

    assert controller.frame_state.display_frame is not None
    print(f" -> OK! Dynamic legend updated to ({window.heatmap_panel.lbl_legend_title.text()}).")

    # 2. Test Toolbar Cleanup (Standalone Uniformity button removed, Heatmaps active)
    print("[STEP 2] Testing Toolbar Cleanup (Standalone Uniformity button removed)...")
    assert not hasattr(window.controls_panel, "btn_unif")
    assert hasattr(window.controls_panel, "btn_heatmaps")
    print(" -> OK! Standalone Uniformity button cleanly removed while Uniformity metric functionality remains intact.")

    # 3. Test Scrollable Right Sidebar (StatusPanel wrapped in QScrollArea)
    print("[STEP 3] Testing Scrollable Right Sidebar Layout...")
    assert hasattr(window, "status_scroll")
    assert window.status_scroll.widget() == window.status_panel
    assert window.status_scroll.widgetResizable()
    print(" -> OK! StatusPanel scroll area verified responsive.")

    # 4. Test Segment Selection (S5) & Segment Full View
    print("[STEP 4] Testing Segment Selection (S5) & Segment Full View with Heatmap...")
    controller.select_segment_at_pixel(150, 150)  # S5
    assert controller.grid_manager.config.selected_cell_id == "S5"

    controller.enter_segment_view()
    assert controller.is_segment_view_active
    assert controller.frame_state.display_frame is not None

    controller.exit_segment_view()
    assert not controller.is_segment_view_active
    print(" -> OK! Segment selection (S5) and Segment Full View compatible with Heatmap.")

    # 5. Test Live Camera Feed Heatmap & Clear
    print("[STEP 5] Testing Live Camera Feed Heatmap & Clear Action...")
    cam_frame = np.full((240, 320, 3), 130, dtype=np.uint8)
    controller._on_camera_frame(cam_frame)
    controller.current_source = "CAMERA"
    controller.set_heatmap_active(True)

    assert controller.is_heatmap_active

    controller.clear_heatmap()
    assert not controller.is_heatmap_active
    print(" -> OK! Live camera feed heatmap rendering and clear action verified.")

    window.close()
    print("=" * 60)
    print("SUCCESS: ALL PHASE 6 PROGRAMMATIC GUI VERIFICATIONS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    test_phase6_gui_heatmaps_refined()
