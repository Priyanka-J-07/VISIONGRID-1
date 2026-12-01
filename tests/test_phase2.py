"""Unit tests for Phase 2 Spatial Grid Segmentation of VisionGrid."""

import numpy as np
from segmentation.grid_manager import GridManager, GridCell, GridConfig
from core.app_controller import AppController


def test_grid_manager_presets_and_cells():
    gm = GridManager()
    assert gm.is_visible is False

    # Test 2x2 Preset
    gm.set_preset("2x2")
    cells_2x2 = gm.calculate_cells(200, 200)
    assert len(cells_2x2) == 4
    assert [c.cell_id for c in cells_2x2] == ["S1", "S2", "S3", "S4"]
    # Check top-left cell bounds
    assert cells_2x2[0].x_min == 0 and cells_2x2[0].y_min == 0
    assert cells_2x2[0].x_max == 100 and cells_2x2[0].y_max == 100
    # Check bottom-right cell bounds
    assert cells_2x2[3].x_min == 100 and cells_2x2[3].y_min == 100
    assert cells_2x2[3].x_max == 200 and cells_2x2[3].y_max == 200

    # Test 3x3 Preset
    gm.set_preset("3x3")
    cells_3x3 = gm.calculate_cells(300, 300)
    assert len(cells_3x3) == 9
    assert cells_3x3[0].cell_id == "S1"
    assert cells_3x3[8].cell_id == "S9"

    # Test 4x4 Preset
    gm.set_preset("4x4")
    cells_4x4 = gm.calculate_cells(400, 400)
    assert len(cells_4x4) == 16
    assert cells_4x4[0].cell_id == "S1"
    assert cells_4x4[15].cell_id == "S16"


def test_grid_manager_custom_dimensions():
    gm = GridManager()
    gm.set_custom(2, 5)  # 2 rows, 5 cols = 10 cells
    cells = gm.calculate_cells(500, 200)
    assert len(cells) == 10
    assert [c.cell_id for c in cells] == [f"S{i}" for i in range(1, 11)]
    assert cells[0].width == 100
    assert cells[0].height == 100


def test_grid_overlay_drawing_non_destructive():
    gm = GridManager(3, 3)
    gm.show_grid()

    dummy_frame = np.zeros((300, 300, 3), dtype=np.uint8)
    overlay = gm.draw_overlay(dummy_frame)

    assert overlay is not None
    assert overlay.shape == dummy_frame.shape
    # Frame shape & original dummy frame content should be untouched
    assert np.array_equal(dummy_frame, np.zeros((300, 300, 3), dtype=np.uint8))
    # Overlay should contain non-zero grid lines/text
    assert np.any(overlay != 0)


def test_grid_manager_cell_selection_and_highlight():
    gm = GridManager(3, 3)
    gm.show_grid()

    # Click in top-left cell S1 (x=10, y=10 on a 300x300 image)
    cell_s1 = gm.select_cell_at_pos(10, 10, 300, 300)
    assert cell_s1 is not None
    assert cell_s1.cell_id == "S1"
    assert gm.config.selected_cell_id == "S1"

    # Click in center cell S5 (x=150, y=150 on a 300x300 image)
    cell_s5 = gm.select_cell_at_pos(150, 150, 300, 300)
    assert cell_s5 is not None
    assert cell_s5.cell_id == "S5"

    # Verify highlight rendering in draw_overlay
    dummy_frame = np.zeros((300, 300, 3), dtype=np.uint8)
    overlay = gm.draw_overlay(dummy_frame)
    assert overlay is not None
    assert np.any(overlay != 0)

    # Clear selection
    gm.select_cell_by_id(None)
    assert gm.config.selected_cell_id is None


def test_app_controller_segment_selection_and_show_hide():
    controller = AppController()
    assert controller.grid_manager.is_visible is False

    controller.set_grid_preset("2x2")
    assert controller.grid_manager.is_visible is True
    assert controller.grid_manager.config.rows == 2
    assert controller.grid_manager.config.cols == 2

    # Test explicit show and hide
    controller.hide_grid()
    assert controller.grid_manager.is_visible is False

    controller.show_grid()
    assert controller.grid_manager.is_visible is True

    # Set frame and select segment by pixel position
    dummy_frame = np.zeros((200, 200, 3), dtype=np.uint8)
    controller.frame_state.set_original_frame(dummy_frame)
    
    controller.select_segment_at_pixel(150, 150)  # Bottom-right cell of 2x2 = S4
    assert controller.grid_manager.config.selected_cell_id == "S4"

    controller.clear_grid()
    assert controller.grid_manager.is_visible is False
    assert controller.grid_manager.config.selected_cell_id is None


def test_app_controller_grid_methods():
    controller = AppController()
    assert controller.grid_manager.is_visible is False

    controller.set_grid_preset("2x2")
    assert controller.grid_manager.is_visible is True
    assert controller.grid_manager.config.rows == 2
    assert controller.grid_manager.config.cols == 2

    controller.set_custom_grid(3, 5)
    assert controller.grid_manager.config.rows == 3
    assert controller.grid_manager.config.cols == 5

    controller.toggle_grid()
    assert controller.grid_manager.is_visible is False

    controller.toggle_grid()
    assert controller.grid_manager.is_visible is True

    controller.clear_grid()
    assert controller.grid_manager.is_visible is False


def test_segment_full_view_cropping_and_restore():
    controller = AppController()
    
    # Load 400x400 frame
    dummy_frame = np.zeros((400, 400, 3), dtype=np.uint8)
    controller.frame_state.set_original_frame(dummy_frame)
    controller.set_grid_preset("2x2")  # 4 cells, 200x200 each

    # Select cell S1 (top-left 0..200, 0..200)
    controller.select_segment_at_pixel(50, 50)
    assert controller.grid_manager.config.selected_cell_id == "S1"

    # Enter Segment Full View
    success = controller.enter_segment_view()
    assert success is True
    assert controller.is_segment_view_active is True

    # Display frame should match cropped cell S1 dimensions (200x200)
    display_frame = controller.frame_state.display_frame
    assert display_frame is not None
    assert display_frame.shape[0] == 200 and display_frame.shape[1] == 200

    # Original frame must remain untouched (400x400)
    assert controller.frame_state.original_frame.shape == (400, 400, 3)

    # Exit Segment Full View
    controller.exit_segment_view()
    assert controller.is_segment_view_active is False

    # Display frame should be restored to full 400x400 image with grid overlay
    restored_display = controller.frame_state.display_frame
    assert restored_display.shape == (400, 400, 3)


