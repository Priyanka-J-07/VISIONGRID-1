"""Unit tests for Phase 4 Live Camera MP4 Video Recording in VisionGrid."""

import os
import tempfile
import numpy as np
from core.video_recorder import VideoRecorder
from core.app_controller import AppController


def test_video_recorder_start_stop():
    with tempfile.TemporaryDirectory() as tmp_dir:
        output_path = os.path.join(tmp_dir, "rec_test.mp4")
        recorder = VideoRecorder()

        success = recorder.start_recording(output_path, width=320, height=240, fps=30.0)
        assert success is True
        assert recorder.is_recording is True

        dummy_frame = np.random.randint(0, 256, (240, 320, 3), dtype=np.uint8)
        for _ in range(10):
            recorder.write_frame(dummy_frame)

        saved_path = recorder.stop_recording()
        assert recorder.is_recording is False
        assert saved_path == output_path
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0


def test_app_controller_recording_workflow():
    with tempfile.TemporaryDirectory() as tmp_dir:
        output_path = os.path.join(tmp_dir, "cam_rec.mp4")
        controller = AppController()

        # Simulate live camera active frame
        cam_frame = np.zeros((300, 400, 3), dtype=np.uint8)
        controller._on_camera_frame(cam_frame)
        controller.current_source = "CAMERA"
        controller.camera_manager._is_active = True

        # Start recording
        started = controller.start_recording(output_path)
        assert started is True
        assert controller.video_recorder.is_recording is True

        # Simulate camera thread emitting 5 frames
        for i in range(5):
            cam_frame[10:50, 10:50] = i * 40
            controller._on_camera_frame(cam_frame)

        stopped_path = controller.stop_recording()
        assert controller.video_recorder.is_recording is False
        assert stopped_path == output_path
        assert os.path.exists(output_path)
