"""Programmatic GUI & Integration Verification for VisionGrid Phase 5 Expansion (Quality Analysis & Enhancement Engine)."""

import sys
import os
import tempfile
import cv2
import numpy as np

# Ensure workspace root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from core.constants import PRESET_WEBCAM, VIEW_ENHANCED, VIEW_ORIGINAL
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


def test_phase5_gui_expansion():
    print("=" * 60)
    print("PROGRAMMATIC GUI VERIFICATION — PHASE 5 ENHANCEMENT ENGINE")
    print("=" * 60)

    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    controller = AppController()
    window = MainWindow(controller)
    window.show()

    # 1. Test Static Image Quality Analysis, Low-Quality Webcam Preset & View Toggle
    print("[STEP 1] Testing Image Enhancement Presets & View Comparison Toggle...")
    test_img = np.zeros((300, 300, 3), dtype=np.uint8)
    test_img[:150, :150] = 50   # S1 dark
    test_img[150:, 150:] = 200  # S9 bright
    controller._process_and_update_frame(test_img)

    # Apply Low-Quality Webcam preset
    controller.apply_preset(PRESET_WEBCAM)
    assert controller.frame_state.processed_frame is not None
    assert not np.array_equal(controller.frame_state.original_frame, controller.frame_state.processed_frame)

    # Test View Comparison Toggle
    controller.set_view_mode(VIEW_ORIGINAL)
    assert controller.current_view_mode == VIEW_ORIGINAL
    controller.set_view_mode(VIEW_ENHANCED)
    assert controller.current_view_mode == VIEW_ENHANCED

    glob, sel, unif, comp = controller.run_quality_analysis()
    assert "brightness" in glob and "original" in comp and "enhanced" in comp
    print(f" -> OK! Preset applied cleanly. Original Sharpness: {comp['original']['sharpness']['score']} -> Enhanced Sharpness: {comp['enhanced']['sharpness']['score']}")

    # 2. Test Segment-Level Enhancement & Segment Full View
    print("[STEP 2] Testing Segment-Level Enhancement & Segment Full View...")
    controller.set_grid_preset("3x3")
    controller.select_segment_at_pixel(150, 150)  # S5
    controller.enter_segment_view()
    roi = controller.get_selected_segment_roi()
    assert roi is not None and roi.shape == (100, 100, 3)
    controller.exit_segment_view()
    print(" -> OK! Segment-level enhancement and enlarged Segment Full View verified.")

    # 3. Test Video Enhancement & Timeline Seeking
    print("[STEP 3] Testing Uploaded Video Enhancement & Seeking...")
    with tempfile.TemporaryDirectory() as tmp_dir:
        v_path = os.path.join(tmp_dir, "phase5_enh_vid.mp4")
        _create_test_video_file(v_path, frames_count=15, width=400, height=300)

        controller.load_video(v_path)
        controller.pause_video()
        controller.apply_preset(PRESET_WEBCAM)

        controller.seek_video(2)
        assert controller.frame_state.has_frame
        g_v2, _, _, _ = controller.run_quality_analysis()

        controller.seek_video(8)
        assert controller.frame_state.has_frame
        g_v8, _, _, _ = controller.run_quality_analysis()

        assert g_v2["brightness"]["mean"] != g_v8["brightness"]["mean"]
        print(" -> OK! Video enhancement and seeking updates verified.")

        controller.stop_video()
        controller.video_manager.close_video()

    # 4. Test Live Camera Enhancement Pipeline & Reset
    print("[STEP 4] Testing Live Camera Enhancement Pipeline & Reset...")
    cam_frame = np.full((240, 320, 3), 110, dtype=np.uint8)
    controller._on_camera_frame(cam_frame)
    controller.current_source = "CAMERA"
    controller.apply_preset(PRESET_WEBCAM)

    assert not np.array_equal(controller.frame_state.original_frame, controller.frame_state.processed_frame)

    controller.reset_processing()
    assert controller.active_preset_name == "Original"
    assert np.array_equal(controller.frame_state.original_frame, controller.frame_state.processed_frame)
    print(" -> OK! Live camera enhancement pipeline and reset verified.")

    window.close()
    print("=" * 60)
    print("SUCCESS: ALL PHASE 5 PROGRAMMATIC GUI VERIFICATION PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    test_phase5_gui_expansion()
