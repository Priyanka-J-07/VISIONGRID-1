"""Unit tests for Phase 1 foundation components of VisionGrid."""

import os
import numpy as np
from core.frame_state import FrameState
from core.image_loader import ImageLoader
from core.app_controller import AppController
from core.constants import MODE_FULL_VIEW, SOURCE_IMAGE, SOURCE_NONE


def test_frame_state_three_tier_pipeline():
    state = FrameState()
    assert not state.has_frame

    # Create dummy 100x100 RGB image
    dummy_img = np.zeros((100, 100, 3), dtype=np.uint8)
    dummy_img[:, :] = [255, 0, 0]  # Red

    state.set_original_frame(dummy_img)
    assert state.has_frame
    assert np.array_equal(state.original_frame, dummy_img)
    assert np.array_equal(state.processed_frame, dummy_img)
    assert np.array_equal(state.display_frame, dummy_img)

    # Modify processed frame
    modified_img = dummy_img.copy()
    modified_img[:, :] = [0, 255, 0]  # Green
    state.processed_frame = modified_img

    assert np.array_equal(state.processed_frame, modified_img)
    # Original frame MUST remain untouched!
    assert np.array_equal(state.original_frame, dummy_img)

    # Reset processing
    state.reset_processing()
    assert np.array_equal(state.processed_frame, dummy_img)


def test_image_loader_unsupported_ext():
    frame, err = ImageLoader.load_image("invalid_path.xyz")
    assert frame is None
    assert "Unsupported file extension" in err or "does not exist" in err


def test_app_controller_initial_state():
    controller = AppController()
    assert controller.current_mode == MODE_FULL_VIEW
    assert controller.current_source == SOURCE_NONE
    assert controller.get_image_dimensions() is None
    assert controller.is_camera_mirrored is False  # DEFAULT must be Natural / Non-Mirrored View!


def test_camera_orientation_defaults_and_mirror_toggle():
    from core.camera_manager import CameraThread
    thread = CameraThread(camera_index=0, mirror=False)
    # Default orientation must be natural (non-mirrored)
    assert thread.is_mirrored() is False

    thread.set_mirror(True)
    assert thread.is_mirrored() is True

    thread.set_mirror(False)
    assert thread.is_mirrored() is False


def test_image_canvas_rendering_and_font_safety():
    """Regression test ensuring ImageCanvas paintEvent executes without QFont or QPainter errors."""
    import sys
    from PySide6.QtWidgets import QApplication
    from ui.image_canvas import ImageCanvas

    app = QApplication.instance() or QApplication(sys.argv)
    canvas = ImageCanvas()
    canvas.resize(600, 400)
    
    # Test rendering placeholder mode
    canvas.repaint()

    # Test rendering active frame mode
    dummy_frame = np.zeros((200, 300, 3), dtype=np.uint8)
    canvas.set_frame(dummy_frame)
    canvas.repaint()
    
def test_full_view_canvas_expansion_and_restore():
    """Test Full View toggle: expanding canvas and hiding panels, then restoring normal layout."""
    import sys
    from PySide6.QtWidgets import QApplication
    from ui.main_window import MainWindow

    app = QApplication.instance() or QApplication(sys.argv)
    controller = AppController()
    window = MainWindow(controller)
    window.show()
    app.processEvents()

    # Initial state: Normal Layout (canvas + status_panel + controls_panel visible)
    assert window.status_panel.isVisible() is True
    assert window.controls_panel.isVisible() is True
    assert window.is_full_view_maximized is False

    # Trigger Full View -> Expand canvas to occupy entire content area
    window._on_full_view_clicked()
    app.processEvents()
    assert window.is_full_view_maximized is True
    assert window.status_panel.isVisible() is False
    assert window.controls_panel.isVisible() is False
    assert window.canvas.btn_exit_full_view.isVisible() is True

    # Exit Full View -> Restore exact normal layout
    window.toggle_full_view_maximized(False)
    app.processEvents()
    assert window.is_full_view_maximized is False
    assert window.status_panel.isVisible() is True
    assert window.controls_panel.isVisible() is True
    assert window.canvas.btn_exit_full_view.isVisible() is False

    window.close()



