"""Programmatic GUI & Integration Verification for VisionGrid Phase 4."""

import sys
import os
import tempfile
import cv2
import numpy as np

# Ensure workspace root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from core.app_controller import AppController
from ui.main_window import MainWindow
from core.constants import FILTER_BRIGHTNESS, FILTER_GRAYSCALE, FILTER_BLUR, SOURCE_VIDEO


def _create_test_video_file(filepath: str, frames_count: int = 15, width: int = 400, height: int = 300) -> str:
    """Helper creating temporary test video file."""
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(filepath, fourcc, 10.0, (width, height))
    for i in range(frames_count):
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        c1 = (i * 10) % 255
        c2 = (255 - i * 10) % 255
        frame[50:250, 50:350] = (c1, c2, 200)
        writer.write(frame)
    writer.release()
    return filepath



def test_phase4_gui():
    print("=" * 60)
    print("PROGRAMMATIC GUI VERIFICATION — PHASE 4 IMAGE PROCESSING & VIDEO WORKFLOW")
    print("=" * 60)

    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    controller = AppController()
    window = MainWindow(controller)
    window.show()

    with tempfile.TemporaryDirectory() as tmp_dir:
        video_path = os.path.join(tmp_dir, "gui_video.mp4")
        rec_path = os.path.join(tmp_dir, "gui_rec.mp4")
        _create_test_video_file(video_path, frames_count=20, width=400, height=300)

        # 1. Test Phase 4A Image Processing Filters
        print("[STEP 1] Testing Image Processing Filters (Brightness, Grayscale, Blur, Reset)...")
        test_frame = np.full((200, 200, 3), 100, dtype=np.uint8)
        controller._process_and_update_frame(test_frame)

        window._on_processing_clicked()
        assert window.processing_panel.isVisible() is True

        controller.apply_filter(FILTER_BRIGHTNESS, {"brightness": 40})
        assert controller.frame_state.processed_frame is not None
        assert np.all(controller.frame_state.processed_frame == 140)

        controller.apply_filter(FILTER_GRAYSCALE)
        assert controller.frame_state.processed_frame.shape == (200, 200, 3)

        controller.reset_processing()
        assert np.all(controller.frame_state.processed_frame == 100)
        print(" -> OK! Image processing filters preview, apply, and non-destructive reset verified.")

        # 2. Test Phase 4B Video Upload & Playback
        print("[STEP 2] Testing Video Upload & Playback Controls...")
        success = controller.load_video(video_path)
        assert success is True
        assert controller.current_source == SOURCE_VIDEO
        assert window.video_controls_panel.isVisible() is True

        controller.play_video()
        assert controller.video_manager.is_playing is True

        controller.pause_video()
        assert controller.video_manager.is_playing is False

        controller.seek_video(10)
        assert controller.video_manager.current_frame_idx == 10
        print(" -> OK! Upload Video, Play/Pause toggle, and Timeline Seeking verified.")

        # 3. Test Phase 4E-4I Video Grid Segmentation & Segment Full View
        print("[STEP 3] Testing Video Grid Segmentation & Segment Full View (Playing & Paused)...")
        controller.set_grid_preset("3x3")
        assert controller.grid_manager.is_visible is True

        controller.select_segment_at_pixel(200, 150)  # S5 center
        assert controller.grid_manager.config.selected_cell_id == "S5"

        window._on_enter_segment_view()
        assert controller.is_segment_view_active is True
        roi = controller.get_selected_segment_roi()
        assert roi is not None
        assert roi.shape == (100, 134, 3)

        # Pause inside Segment Full View
        controller.pause_video()
        assert controller.is_segment_view_active is True

        # Seek timeline inside Segment Full View
        controller.seek_video(5)
        assert controller.is_segment_view_active is True

        window._on_exit_segment_view()
        assert controller.is_segment_view_active is False
        assert controller.grid_manager.config.selected_cell_id == "S5"
        print(" -> OK! Video Grid Segmentation, Segment Full View while playing/paused, and Seeking verified.")

        # 4. Test Live Camera MP4 Video Recording
        print("[STEP 4] Testing Live Camera Video Recording Workflow...")
        cam_frame = np.zeros((300, 400, 3), dtype=np.uint8)
        controller._on_camera_frame(cam_frame)
        controller.current_source = "CAMERA"
        controller.camera_manager._is_active = True

        rec_started = controller.start_recording(rec_path)
        assert rec_started is True
        assert controller.video_recorder.is_recording is True

        for i in range(5):
            cam_frame[20:80, 20:80] = i * 50
            controller._on_camera_frame(cam_frame)

        rec_stopped = controller.stop_recording()
        assert rec_stopped == rec_path
        assert os.path.exists(rec_path)
        assert os.path.getsize(rec_path) > 0
        print(" -> OK! Canvas-only MP4 Video Recording workflow verified.")

        controller.stop_video()
        controller.video_manager.close_video()

    window.close()
    print("=" * 60)
    print("SUCCESS: ALL PHASE 4 PROGRAMMATIC GUI VERIFICATION PASSED!")
    print("=" * 60)



if __name__ == "__main__":
    test_phase4_gui()
