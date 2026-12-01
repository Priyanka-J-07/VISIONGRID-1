"""Programmatic GUI & Integration Verification for VisionGrid Phase 2."""

import sys
import os
import numpy as np

# Ensure workspace root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from core.app_controller import AppController
from ui.main_window import MainWindow

def test_phase2_gui():
    print("=" * 60)
    print("PROGRAMMATIC GUI VERIFICATION — PHASE 2 GRID SEGMENTATION")
    print("=" * 60)

    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    controller = AppController()
    window = MainWindow(controller)
    window.show()

    # Load dummy test image frame
    test_frame = np.zeros((400, 600, 3), dtype=np.uint8)
    cv2_blue = (255, 0, 0)
    test_frame[100:300, 100:500] = cv2_blue
    controller.frame_state.set_original_frame(test_frame)
    controller.current_source = "IMAGE"
    controller._apply_overlays_and_emit()

    # 1. Test Preset 2x2
    print("[STEP 1] Setting Preset 2x2...")
    controller.set_grid_preset("2x2")
    assert controller.grid_manager.is_visible is True
    assert controller.grid_manager.config.rows == 2
    assert controller.grid_manager.config.cols == 2
    print(" -> OK! 2x2 Grid active.")

    # 2. Test Cell Click Selection
    print("[STEP 2] Simulating click at (150, 100) -> Cell S1...")
    controller.select_segment_at_pixel(150, 100)
    assert controller.grid_manager.config.selected_cell_id == "S1"
    print(f" -> OK! Selected Cell: {controller.grid_manager.config.selected_cell_id}")

    # 3. Test Segment Full View (Enlarged inspection of S1)
    print("[STEP 3] Entering Segment Full View for S1...")
    controller.enter_segment_view("S1")
    assert controller.is_segment_view_active is True
    print(" -> OK! Segment Full View active for S1.")

    print("[STEP 4] Exiting Segment Full View...")
    controller.exit_segment_view()
    assert controller.is_segment_view_active is False
    print(" -> OK! Restored grid segmentation.")

    # 5. Test Preset 4x4
    print("[STEP 5] Setting Preset 4x4...")
    controller.set_grid_preset("4x4")
    assert controller.grid_manager.config.rows == 4
    assert controller.grid_manager.config.cols == 4
    print(" -> OK! 4x4 Grid active.")

    # 6. Test Custom Grid 3x5
    print("[STEP 6] Setting Custom Grid 3x5...")
    controller.set_custom_grid(3, 5)
    assert controller.grid_manager.config.rows == 3
    assert controller.grid_manager.config.cols == 5
    print(" -> OK! Custom 3x5 Grid active.")

    # 7. Test Hide & Show Grid
    print("[STEP 7] Hiding & Showing Grid...")
    controller.hide_grid()
    assert controller.grid_manager.is_visible is False
    controller.show_grid()
    assert controller.grid_manager.is_visible is True
    print(" -> OK! Hide/Show controls working.")

    # 8. Test Clear Grid
    print("[STEP 8] Clearing Grid...")
    controller.clear_grid()
    assert controller.grid_manager.is_visible is False
    assert controller.grid_manager.config.selected_cell_id is None
    print(" -> OK! Grid cleared.")

    window.close()
    print("=" * 60)
    print("SUCCESS: ALL PHASE 2 PROGRAMMATIC GUI VERIFICATION PASSED!")
    print("=" * 60)

if __name__ == "__main__":
    test_phase2_gui()

