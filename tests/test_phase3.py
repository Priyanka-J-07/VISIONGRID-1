"""Unit tests for Phase 3 Segment Selection & Enlargement of VisionGrid."""

import numpy as np
from core.app_controller import AppController
from segmentation.grid_manager import GridManager, GridCell


def test_segment_selection_accuracy():
    controller = AppController()
    dummy_frame = np.zeros((300, 300, 3), dtype=np.uint8)
    controller.frame_state.set_original_frame(dummy_frame)
    controller.set_grid_preset("3x3")

    # Click inside S1 (top-left cell: 0..100, 0..100)
    controller.select_segment_at_pixel(50, 50)
    assert controller.grid_manager.config.selected_cell_id == "S1"

    # Click inside S5 (center cell: 100..200, 100..200)
    controller.select_segment_at_pixel(150, 150)
    assert controller.grid_manager.config.selected_cell_id == "S5"

    # Click inside S9 (bottom-right cell: 200..300, 200..300)
    controller.select_segment_at_pixel(250, 250)
    assert controller.grid_manager.config.selected_cell_id == "S9"


def test_s_number_mapping():
    gm = GridManager(rows=2, cols=3)
    cells = gm.calculate_cells(300, 200)
    assert len(cells) == 6
    assert [c.cell_id for c in cells] == ["S1", "S2", "S3", "S4", "S5", "S6"]
    assert cells[0].row == 0 and cells[0].col == 0
    assert cells[5].row == 1 and cells[5].col == 2


def test_roi_accuracy():
    controller = AppController()
    dummy_frame = np.zeros((400, 600, 3), dtype=np.uint8)
    controller.frame_state.set_original_frame(dummy_frame)
    controller.set_grid_preset("2x2")  # Cells: 200x300 each

    bounds = controller.get_selected_segment_bounds()
    assert bounds is None  # No selection yet

    controller.select_segment_at_pixel(100, 100)  # S1 (top-left)
    bounds = controller.get_selected_segment_bounds()
    assert bounds == (0, 0, 300, 200)

    roi = controller.get_selected_segment_roi()
    assert roi is not None
    assert roi.shape == (200, 300, 3)  # Exact ROI dimensions height x width


def test_segment_enlargement():
    controller = AppController()
    dummy_frame = np.zeros((400, 400, 3), dtype=np.uint8)
    controller.frame_state.set_original_frame(dummy_frame)
    controller.set_grid_preset("2x2")

    controller.select_segment_at_pixel(300, 300)  # S4 (bottom-right: 200..400, 200..400)
    assert controller.grid_manager.config.selected_cell_id == "S4"

    controller.enter_segment_view()
    assert controller.is_segment_view_active is True
    
    display_frame = controller.frame_state.display_frame
    assert display_frame is not None
    assert display_frame.shape[0] == 200 and display_frame.shape[1] == 200


def test_enter_exit_segment_view():
    controller = AppController()
    dummy_frame = np.zeros((300, 300, 3), dtype=np.uint8)
    controller.frame_state.set_original_frame(dummy_frame)
    controller.set_grid_preset("3x3")

    controller.enter_segment_view("S2")
    assert controller.is_segment_view_active is True
    assert controller.grid_manager.config.selected_cell_id == "S2"

    controller.exit_segment_view()
    assert controller.is_segment_view_active is False
    assert controller.grid_manager.config.selected_cell_id == "S2"  # Highlight preserved


def test_camera_updating_live_segment():
    controller = AppController()
    frame1 = np.zeros((200, 200, 3), dtype=np.uint8)
    controller.frame_state.set_original_frame(frame1)
    controller.set_grid_preset("2x2")
    controller.select_segment_at_pixel(10, 10)  # S1
    controller.enter_segment_view()

    # Simulate camera thread emitting new frame (frame2 with white pixels in S1)
    frame2 = np.zeros((200, 200, 3), dtype=np.uint8)
    frame2[0:100, 0:100] = 255
    controller._on_camera_frame(frame2)

    assert controller.is_segment_view_active is True
    display_frame = controller.frame_state.display_frame
    assert display_frame is not None
    # Cropped segment S1 should reflect updated live camera frame content
    assert np.any(display_frame > 0)


def test_non_destructive_frame_state():
    controller = AppController()
    original = np.ones((300, 300, 3), dtype=np.uint8) * 100
    controller.frame_state.set_original_frame(original)
    controller.set_grid_preset("3x3")
    controller.select_segment_at_pixel(150, 150)
    controller.enter_segment_view()

    # Original frame array must remain untouched
    assert np.array_equal(controller.frame_state.original_frame, original)
    assert controller.frame_state.original_frame.shape == (300, 300, 3)

    controller.exit_segment_view()
    assert np.array_equal(controller.frame_state.original_frame, original)


def test_custom_roi_selection_and_extraction():
    controller = AppController()
    frame = np.zeros((400, 500, 3), dtype=np.uint8)
    frame[50:150, 100:250] = 200  # Highlight sub-region
    controller.frame_state.set_original_frame(frame)

    assert controller.custom_roi is None
    controller.set_custom_roi(100, 50, 250, 150)
    assert controller.custom_roi == (100, 50, 250, 150)

    roi_crop = controller.get_custom_roi_frame()
    assert roi_crop is not None
    assert roi_crop.shape == (100, 150, 3)
    assert np.mean(roi_crop) == 200

    controller.clear_custom_roi()
    assert controller.custom_roi is None

