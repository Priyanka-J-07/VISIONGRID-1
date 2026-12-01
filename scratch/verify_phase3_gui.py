"""Programmatic GUI & Integration Verification for VisionGrid Phase 3."""

import sys
import os
import numpy as np

# Ensure workspace root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from core.app_controller import AppController
from ui.main_window import MainWindow

def test_phase3_gui():
    print("=" * 60)
    print("PROGRAMMATIC GUI VERIFICATION — PHASE 3 SEGMENT SELECTION & ENLARGEMENT")
    print("=" * 60)

    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    controller = AppController()
    window = MainWindow(controller)
    window.show()

    # Load 600x400 test frame
    test_frame = np.zeros((400, 600, 3), dtype=np.uint8)
    controller.frame_state.set_original_frame(test_frame)
    controller.current_source = "IMAGE"
    controller._apply_overlays_and_emit()

    # 1. Test 3x3 Grid & Segment Selection (S5)
    print("[STEP 1] Setting 3x3 Grid and selecting center segment S5...")
    controller.set_grid_preset("3x3")
    controller.select_segment_at_pixel(300, 200)  # Center pixel
    assert controller.grid_manager.config.selected_cell_id == "S5"
    bounds = controller.get_selected_segment_bounds()
    assert bounds == (200, 133, 400, 267)
    print(f" -> OK! Selected S5 with exact ROI pixel bounds: {bounds}")

    # 2. Test Entering Segment Full View
    print("[STEP 2] Entering Segment Full View for S5...")
    window._on_enter_segment_view()
    assert controller.is_segment_view_active is True
    roi = controller.get_selected_segment_roi()
    assert roi is not None
    assert roi.shape == (134, 200, 3)  # Height x Width of cell S5
    print(" -> OK! Segment Full View displaying enlarged ROI S5.")

    # 3. Test Exiting Segment Full View via button action / shortcut
    print("[STEP 3] Exiting Segment Full View...")
    window._on_exit_segment_view()
    assert controller.is_segment_view_active is False
    assert controller.grid_manager.config.selected_cell_id == "S5"
    print(" -> OK! Restored full grid view; S5 highlight preserved.")

    # 4. Test Live Camera Feed Frame Update inside Segment View
    print("[STEP 4] Simulating Live Camera Frame Stream inside Segment View...")
    controller.enter_segment_view("S5")
    cam_frame = np.zeros((400, 600, 3), dtype=np.uint8)
    cam_frame[133:267, 200:400] = (0, 255, 0)  # Green in S5
    controller._on_camera_frame(cam_frame)
    display_frame = controller.frame_state.display_frame
    assert display_frame is not None
    assert np.any(display_frame[:, :, 1] == 255)  # Green channel present in display frame
    print(" -> OK! Live camera stream updates enlarged segment view seamlessly.")

    controller.exit_segment_view()
    window.close()
    print("=" * 60)
    print("SUCCESS: ALL PHASE 3 PROGRAMMATIC GUI VERIFICATION PASSED!")
    print("=" * 60)

if __name__ == "__main__":
    test_phase3_gui()
