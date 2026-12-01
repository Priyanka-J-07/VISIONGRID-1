"""Unit tests for Phase 4 Video Input, Playback & Video Grid Inspection in VisionGrid."""

import os
import tempfile
import cv2
import numpy as np
from core.app_controller import AppController
from core.video_manager import VideoManager
from core.constants import SOURCE_VIDEO


def _create_sample_video_file(filepath: str, frames_count: int = 15, width: int = 300, height: int = 200) -> str:
    """Helper creating a temporary test MP4 video file with changing color blocks."""
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(filepath, fourcc, 10.0, (width, height))
    for i in range(frames_count):
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        # Draw frame index number / color shift
        val = (i * 15) % 255
        frame[:, :] = (val, 255 - val, 128)
        writer.write(frame)
    writer.release()
    return filepath


def test_video_manager_loading_and_seeking():
    with tempfile.TemporaryDirectory() as tmp_dir:
        video_path = os.path.join(tmp_dir, "test_video.mp4")
        _create_sample_video_file(video_path, frames_count=20, width=300, height=200)

        vm = VideoManager()
        success = vm.load_video(video_path)
        assert success is True
        assert vm.is_loaded is True
        assert vm.width == 300
        assert vm.height == 200
        assert vm.total_frames == 20

        # Test seeking
        vm.seek_frame(10)
        assert vm.current_frame_idx == 10

        vm.step_forward()
        assert vm.current_frame_idx == 11

        vm.step_backward()
        assert vm.current_frame_idx == 10

        vm.close_video()
        assert vm.is_loaded is False


def test_app_controller_video_pipeline():
    with tempfile.TemporaryDirectory() as tmp_dir:
        video_path = os.path.join(tmp_dir, "test_video.mp4")
        _create_sample_video_file(video_path, frames_count=15, width=400, height=300)

        controller = AppController()
        success = controller.load_video(video_path)
        assert success is True
        assert controller.current_source == SOURCE_VIDEO
        assert controller.frame_state.has_frame is True

        # Test grid segmentation on video frame
        controller.set_grid_preset("2x2")
        assert controller.grid_manager.is_visible is True

        # Select segment S1 (top-left cell 0..200, 0..150)
        controller.select_segment_at_pixel(50, 50)
        assert controller.grid_manager.config.selected_cell_id == "S1"

        # Enter Segment Full View on video
        controller.enter_segment_view("S1")
        assert controller.is_segment_view_active is True
        
        roi = controller.get_selected_segment_roi()
        assert roi is not None
        assert roi.shape == (150, 200, 3)

        # Seek video while in Segment Full View
        controller.seek_video(5)
        assert controller.is_segment_view_active is True
        assert controller.frame_state.display_frame is not None

        controller.exit_segment_view()
        assert controller.is_segment_view_active is False
        controller.stop_video()
        controller.video_manager.close_video()

