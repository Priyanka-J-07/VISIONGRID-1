"""Main Window component for VisionGrid PySide6 application."""

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QScrollArea

from core.app_controller import AppController
from core.constants import (
    APP_NAME, APP_VERSION, MODE_FULL_VIEW, SOURCE_CAMERA, SOURCE_IMAGE, SOURCE_VIDEO, SOURCE_NONE
)
from ui.image_canvas import ImageCanvas
from ui.status_panel import StatusPanel
from ui.controls_panel import ControlsPanel
from ui.roi_panel import RoiPanel
from ui.segmentation_panel import SegmentationPanel
from ui.video_controls_panel import VideoControlsPanel
from ui.processing_panel import ProcessingPanel
from ui.heatmap_panel import HeatmapPanel
from ui.detection_panel import DetectionPanel
from ui.dialogs import DialogUtils


class MainWindow(QMainWindow):
    """Primary GUI Window assembling Canvas, Controls, Video Toolbar, Processing, and Status information."""

    def __init__(self, controller: AppController):
        super().__init__()
        self.controller = controller

        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION} — Real-Time Vision Workspace")
        self.resize(1280, 720)
        self.setMinimumSize(960, 540)
        self.setStyleSheet("background-color: #0f172a; color: #f8fafc;")

        # Central Widget & Main Layout
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        main_v_layout = QVBoxLayout(central_widget)
        main_v_layout.setContentsMargins(0, 0, 0, 0)
        main_v_layout.setSpacing(0)

        # Middle Content Area (Canvas + Right Status Panel)
        content_h_layout = QHBoxLayout()
        content_h_layout.setContentsMargins(0, 0, 0, 0)
        content_h_layout.setSpacing(0)

        self.canvas = ImageCanvas(self)
        self.status_panel = StatusPanel(self)

        self.status_scroll = QScrollArea(self)
        self.status_scroll.setWidget(self.status_panel)
        self.status_scroll.setWidgetResizable(True)
        self.status_scroll.setMinimumWidth(280)
        self.status_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.status_scroll.setStyleSheet("QScrollArea { border: none; background-color: #0f172a; }")

        content_h_layout.addWidget(self.canvas, stretch=1)
        content_h_layout.addWidget(self.status_scroll, stretch=0)

        # Sub-Toolbars (ROI, Segmentation, Processing, Heatmaps, Detection, Video Controls)
        self.roi_panel = RoiPanel(self)
        self.roi_panel.hide()

        self.segmentation_panel = SegmentationPanel(self)
        self.segmentation_panel.hide()

        self.processing_panel = ProcessingPanel(self)
        self.processing_panel.hide()

        self.heatmap_panel = HeatmapPanel(self)
        self.heatmap_panel.hide()

        self.detection_panel = DetectionPanel(self)
        self.detection_panel.hide()

        self.video_controls_panel = VideoControlsPanel(self)
        self.video_controls_panel.hide()

        self.controls_panel = ControlsPanel(self)

        main_v_layout.addLayout(content_h_layout, stretch=1)
        main_v_layout.addWidget(self.roi_panel, stretch=0)
        main_v_layout.addWidget(self.segmentation_panel, stretch=0)
        main_v_layout.addWidget(self.processing_panel, stretch=0)
        main_v_layout.addWidget(self.heatmap_panel, stretch=0)
        main_v_layout.addWidget(self.detection_panel, stretch=0)
        main_v_layout.addWidget(self.video_controls_panel, stretch=0)
        main_v_layout.addWidget(self.controls_panel, stretch=0)



        self.is_full_view_maximized: bool = False

        # Connect controller signals
        self.controller.frame_updated.connect(self._on_frame_updated)
        self.controller.status_changed.connect(self._on_status_changed)
        self.controller.source_changed.connect(self._on_source_changed)
        self.controller.mode_changed.connect(self._on_mode_changed)
        self.controller.mirror_changed.connect(self._on_mirror_changed)
        self.controller.grid_updated.connect(self._on_grid_updated)
        self.controller.recording_changed.connect(self._on_recording_changed)
        self.controller.quality_analysis_updated.connect(self.status_panel.update_quality_analysis)


        # Connect video manager signals to video toolbar
        self.controller.video_manager.position_changed.connect(self.video_controls_panel.update_position)
        self.controller.video_manager.state_changed.connect(self.video_controls_panel.set_playback_state)
        self.controller.video_recorder.timer_tick.connect(
            lambda sec: self.video_controls_panel.set_recording_state(True, sec)
        )

        # Connect control panel actions
        self.controls_panel.full_view_clicked.connect(self._on_full_view_clicked)
        self.controls_panel.segmentation_clicked.connect(self._on_segmentation_clicked)
        self.controls_panel.processing_clicked.connect(self._on_processing_clicked)
        self.controls_panel.heatmaps_clicked.connect(self._on_heatmaps_clicked)
        self.controls_panel.objects_clicked.connect(self._on_objects_clicked)
        self.controls_panel.upload_clicked.connect(self._on_upload_clicked)
        self.controls_panel.upload_video_clicked.connect(self._on_upload_video_clicked)
        self.controls_panel.start_camera_clicked.connect(self._on_start_camera_clicked)
        self.controls_panel.stop_camera_clicked.connect(self._on_stop_camera_clicked)
        self.controls_panel.record_camera_clicked.connect(self._on_record_camera_clicked)
        self.controls_panel.mirror_camera_clicked.connect(self._on_mirror_camera_clicked)
        self.controls_panel.draw_roi_clicked.connect(self._on_draw_roi_clicked)
        self.controls_panel.reset_clicked.connect(self._on_reset_clicked)
        self.controls_panel.exit_clicked.connect(self.close)

        # Connect canvas ROI signals
        self.canvas.roi_selected.connect(self._on_roi_selected)
        self.canvas.roi_cleared.connect(self._on_roi_cleared)

        # Connect ROI sub-bar actions
        self.roi_panel.roi_toggle_clicked.connect(self._on_roi_toggle_clicked)
        self.roi_panel.draw_roi_clicked.connect(self._on_enter_roi_draw_mode)
        self.roi_panel.clear_roi_clicked.connect(self._on_clear_roi_clicked)
        self.roi_panel.zoom_roi_clicked.connect(self._on_zoom_roi_clicked)
        self.roi_panel.reset_zoom_clicked.connect(self._on_reset_zoom_clicked)
        self.roi_panel.roi_fullscreen_clicked.connect(self._on_roi_fullscreen_clicked)

        self.canvas.exit_roi_zoom_requested.connect(self._on_reset_zoom_clicked)
        self.canvas.exit_roi_fullscreen_requested.connect(self._on_exit_roi_fullscreen_clicked)

        # Connect segmentation sub-bar actions
        self.segmentation_panel.preset_selected.connect(self.controller.set_grid_preset)
        self.segmentation_panel.custom_grid_requested.connect(self.controller.set_custom_grid)
        self.segmentation_panel.show_grid_clicked.connect(self.controller.show_grid)
        self.segmentation_panel.hide_grid_clicked.connect(self.controller.hide_grid)
        self.segmentation_panel.toggle_grid_clicked.connect(self.controller.toggle_grid)
        self.segmentation_panel.clear_grid_clicked.connect(self.controller.clear_grid)
        self.segmentation_panel.view_segment_clicked.connect(self._on_enter_segment_view)

        # Connect processing sub-bar actions
        self.processing_panel.filter_preview_requested.connect(self.controller.apply_filter)
        self.processing_panel.filter_apply_requested.connect(self.controller.apply_filter)
        self.processing_panel.preset_applied.connect(self.controller.apply_preset)
        self.processing_panel.view_mode_toggled.connect(self.controller.set_view_mode)
        self.processing_panel.reset_processing_requested.connect(self.controller.reset_processing)

        # Connect heatmap sub-bar actions
        self.heatmap_panel.heatmap_toggled.connect(self.controller.set_heatmap_active)
        self.heatmap_panel.metric_changed.connect(self.controller.set_heatmap_metric)
        self.heatmap_panel.palette_changed.connect(self.controller.set_heatmap_palette)
        self.heatmap_panel.opacity_changed.connect(self.controller.set_heatmap_opacity)
        self.heatmap_panel.clear_requested.connect(self.controller.clear_heatmap)
        self.controller.heatmap_updated.connect(lambda active, metric: self.heatmap_panel.set_active_state(active))

        # Connect detection sub-bar actions
        self.detection_panel.detection_toggled.connect(self.controller.set_detection_active)
        self.detection_panel.confidence_changed.connect(self.controller.set_detection_conf)
        self.detection_panel.clear_requested.connect(self.controller.clear_detections)
        self.controller.detection_updated.connect(self.status_panel.update_detection_info)
        self.controller.detection_updated.connect(lambda summary: self.detection_panel.set_active_state(summary.get("active", False)))

        # Connect video sub-bar actions
        self.video_controls_panel.toggle_play_clicked.connect(self.controller.toggle_video_play)
        self.video_controls_panel.stop_clicked.connect(self.controller.stop_video)
        self.video_controls_panel.seek_requested.connect(self.controller.seek_video)
        self.video_controls_panel.step_forward_clicked.connect(self.controller.step_video_forward)
        self.video_controls_panel.step_backward_clicked.connect(self.controller.step_video_backward)

        # Canvas click & double-click / overlay exit button for Full View & segment selection
        self.canvas.canvas_clicked.connect(self.controller.select_segment_at_pixel)
        self.canvas.view_segment_requested.connect(self._on_canvas_double_clicked)
        self.canvas.toggle_fullscreen_requested.connect(self._on_full_view_clicked)
        self.canvas.exit_full_view_requested.connect(lambda: self.toggle_full_view_maximized(False))
        self.canvas.exit_segment_view_requested.connect(self._on_exit_segment_view)

        # Initial UI update
        self._update_status_display()

    def _on_draw_roi_clicked(self):
        """Toggle ROI sub-toolbar and set drawing mode."""
        is_visible = self.roi_panel.isVisible()
        if is_visible:
            self.roi_panel.hide()
            self.canvas.set_roi_mode(False)
            self.controller.set_roi_mode_active(False)
        else:
            self.roi_panel.show()
            self.segmentation_panel.hide()
            self.processing_panel.hide()
            self.heatmap_panel.hide()
            self.detection_panel.hide()
            self.canvas.set_roi_mode(True)
            self.controller.set_roi_mode_active(True)
            self.controls_panel.update_roi_button_state(True)

    def _on_roi_toggle_clicked(self, enabled: bool):
        """Handler for ROI ON/OFF toggle."""
        self.canvas.set_roi_enabled(enabled)
        self.controller.set_roi_enabled(enabled)
        self._update_status_display()

    def _on_enter_roi_draw_mode(self):
        """Handler to start ROI click-and-drag drawing mode on canvas."""
        self.canvas.set_roi_enabled(True)
        self.roi_panel.update_toggle_state(True)
        self.controller.set_roi_enabled(True)
        self.canvas.set_roi_mode(True)
        self.controller.set_roi_mode_active(True)
        self._update_status_display()

    def _on_clear_roi_clicked(self):
        """Handler to clear current ROI selection."""
        self.canvas.clear_roi()
        self.controller.clear_custom_roi()
        self.canvas.set_roi_zoom_active(False)
        self.canvas.set_roi_mode(False)
        self.controller.set_roi_mode_active(False)
        self._update_status_display()

    def _on_zoom_roi_clicked(self):
        """Handler to zoom canvas view to selected ROI."""
        success = self.controller.enter_roi_zoom()
        if success:
            self.canvas.set_roi_zoom_active(True)

    def _on_reset_zoom_clicked(self):
        """Handler to reset ROI zoom back to full canvas view."""
        self.controller.exit_roi_zoom()
        self.canvas.set_roi_zoom_active(False)

    def _on_roi_fullscreen_clicked(self):
        """Handler to enter ROI fullscreen workspace."""
        if self.controller.custom_roi is None:
            self.controller.status_changed.emit("ROI Fullscreen requires an active Region of Interest selection.")
            return
        self.controller.enter_roi_zoom()
        self.canvas.set_roi_zoom_active(False)
        self.canvas.set_roi_fullscreen_active(True)
        self.status_scroll.hide()
        self.controls_panel.hide()
        self.roi_panel.hide()
        self.segmentation_panel.hide()
        self.processing_panel.hide()
        self.heatmap_panel.hide()
        self.detection_panel.hide()
        self.video_controls_panel.hide()

    def _on_exit_roi_fullscreen_clicked(self):
        """Handler to exit ROI fullscreen workspace."""
        self.canvas.set_roi_fullscreen_active(False)
        self.controller.exit_roi_zoom()
        self.status_scroll.show()
        self.controls_panel.show()
        self.roi_panel.show()




        # Connect video sub-bar actions
        self.video_controls_panel.toggle_play_clicked.connect(self.controller.toggle_video_play)
        self.video_controls_panel.stop_clicked.connect(self.controller.stop_video)
        self.video_controls_panel.seek_requested.connect(self.controller.seek_video)
        self.video_controls_panel.step_forward_clicked.connect(self.controller.step_video_forward)
        self.video_controls_panel.step_backward_clicked.connect(self.controller.step_video_backward)

        # Canvas click & double-click / overlay exit button for Full View & segment selection
        self.canvas.canvas_clicked.connect(self.controller.select_segment_at_pixel)
        self.canvas.view_segment_requested.connect(self._on_canvas_double_clicked)
        self.canvas.toggle_fullscreen_requested.connect(self._on_full_view_clicked)
        self.canvas.exit_full_view_requested.connect(lambda: self.toggle_full_view_maximized(False))
        self.canvas.exit_segment_view_requested.connect(self._on_exit_segment_view)

        # Initial UI update
        self._update_status_display()

    def _on_canvas_double_clicked(self):
        """On double click, enter Segment View if grid cell is selected, otherwise toggle Full View."""
        if self.controller.grid_manager.is_visible and self.controller.grid_manager.config.selected_cell_id and not self.controller.is_segment_view_active:
            self._on_enter_segment_view()
        else:
            self._on_full_view_clicked()

    def _on_enter_segment_view(self):
        """User requested to view selected segment enlarged."""
        success = self.controller.enter_segment_view()
        if success:
            self.canvas.set_segment_view_active(True)

    def _on_exit_segment_view(self):
        """User requested to exit enlarged segment view."""
        self.controller.exit_segment_view()
        self.canvas.set_segment_view_active(False)

    def toggle_full_view_maximized(self, enable=None):
        """Expands the camera/image canvas to occupy 100% of application area by hiding panels."""
        if enable is None:
            enable = not self.is_full_view_maximized
        self.is_full_view_maximized = enable
        if enable:
            self.status_panel.hide()
            self.controls_panel.hide()
            self.segmentation_panel.hide()
            self.processing_panel.hide()
            self.video_controls_panel.hide()
            self.canvas.set_full_view_active(True)
            self.controller.status_changed.emit("Full View: Canvas expanded to maximum application area (Press ESC or click Exit Full View).")
        else:
            self.status_panel.show()
            self.controls_panel.show()
            if self.controller.current_mode == "Grid Segmentation":
                self.segmentation_panel.show()
            elif self.controller.current_mode == "Image Processing":
                self.processing_panel.show()
            if self.controller.current_source == SOURCE_VIDEO or self.controller.video_recorder.is_recording:
                self.video_controls_panel.show()
            self.canvas.set_full_view_active(False)
            self.controller.status_changed.emit("Returned to normal layout.")
        self.controller.set_mode(MODE_FULL_VIEW)

    def keyPressEvent(self, event):
        """Handle keyboard shortcuts like Esc, Space (play/pause video), or F11 for Full View presentation."""
        if event.key() == Qt.Key.Key_Escape:
            if self.controller.is_segment_view_active:
                self._on_exit_segment_view()
            elif self.is_full_view_maximized:
                self.toggle_full_view_maximized(False)
            elif self.isFullScreen():
                self.showNormal()
                self.status_panel.show()
                self.controls_panel.show()
                self.controller.status_changed.emit("Exited Fullscreen mode.")
        elif event.key() == Qt.Key.Key_Space and self.controller.current_source == SOURCE_VIDEO:
            self.controller.toggle_video_play()
        elif event.key() == Qt.Key.Key_F11:
            self._toggle_fullscreen()
        else:
            super().keyPressEvent(event)

    def _toggle_fullscreen(self):
        """Toggles OS Windowed / Fullscreen presentation mode."""
        if self.isFullScreen():
            self.showNormal()
            if not self.is_full_view_maximized:
                self.status_panel.show()
                self.controls_panel.show()
            self.controller.status_changed.emit("Returned to standard window mode.")
        else:
            self.showFullScreen()
            self.controller.status_changed.emit("Entered OS Fullscreen view.")

    def _on_frame_updated(self):
        """Called when a new frame is ready to paint on canvas."""
        display_frame = self.controller.frame_state.display_frame
        self.canvas.set_frame(display_frame)
        self._update_status_display()

    def _on_status_changed(self, message: str):
        """Update status message in status panel."""
        self.status_panel.set_status(message)

    def _on_source_changed(self, source: str):
        """Update active source state in UI."""
        is_camera = (source == SOURCE_CAMERA)
        is_video = (source == SOURCE_VIDEO)
        self.controls_panel.set_camera_active_state(is_camera)
        
        if is_video:
            self.video_controls_panel.set_video_info(
                self.controller.video_manager.total_frames,
                self.controller.video_manager.fps
            )
            self.video_controls_panel.show()
        elif not self.controller.video_recorder.is_recording:
            self.video_controls_panel.hide()

        self._update_status_display()

    def _on_mode_changed(self, mode: str):
        """Update active mode state in UI."""
        self._update_status_display()

    def _on_mirror_changed(self, is_mirrored: bool):
        """Update control panel button state when mirror setting changes."""
        self.controls_panel.update_mirror_button_state(is_mirrored)
        self._update_status_display()

    def _on_recording_changed(self, is_recording: bool, filepath: str):
        """Called when recording starts or stops."""
        self.controls_panel.update_recording_button_state(is_recording)
        if is_recording:
            self.video_controls_panel.set_recording_state(True, 0)
            self.video_controls_panel.show()
        else:
            self.video_controls_panel.set_recording_state(False, 0)
            if self.controller.current_source != SOURCE_VIDEO:
                self.video_controls_panel.hide()

    def _on_mirror_camera_clicked(self, enabled: bool):
        self.controller.set_camera_mirror(enabled)

    def _on_segmentation_clicked(self):
        """Toggle segmentation sub-toolbar and set mode."""
        is_visible = self.segmentation_panel.isVisible()
        if is_visible:
            self.segmentation_panel.hide()
        else:
            self.segmentation_panel.show()
            self.processing_panel.hide()
            self.controller.set_mode("Grid Segmentation")
            if not self.controller.grid_manager.is_visible:
                self.controller.set_grid_preset("3x3")

    def _on_processing_clicked(self):
        """Toggle image processing sub-toolbar and set mode."""
        is_visible = self.processing_panel.isVisible()
        if is_visible:
            self.processing_panel.hide()
        else:
            self.processing_panel.show()
            self.segmentation_panel.hide()
            self.heatmap_panel.hide()
            self.controller.set_mode("Image Processing")

    def _on_heatmaps_clicked(self):
        """Toggle quality heatmaps sub-toolbar and activate heatmap overlay."""
        is_visible = self.heatmap_panel.isVisible()
        if is_visible:
            self.heatmap_panel.hide()
        else:
            self.heatmap_panel.show()
            self.segmentation_panel.hide()
            self.processing_panel.hide()
            self.detection_panel.hide()
            self.controller.set_mode("Quality Heatmaps")
            if not self.controller.is_heatmap_active:
                self.controller.set_heatmap_active(True)

    def _on_objects_clicked(self):
        """Toggle object detection sub-toolbar and activate detection overlay."""
        is_visible = self.detection_panel.isVisible()
        if is_visible:
            self.detection_panel.hide()
        else:
            self.detection_panel.show()
            self.detection_panel.update_detector_status()
            self.segmentation_panel.hide()
            self.processing_panel.hide()
            self.heatmap_panel.hide()
            self.controller.set_mode("Object Detection")
            if not self.controller.is_detection_active:
                self.controller.set_detection_active(True)




    def _on_grid_updated(self):
        self._update_status_display()

    def _update_status_display(self):
        """Refreshes status panel numbers and labels."""
        dims = self.controller.get_image_dimensions()
        res_str = f"{dims.width} x {dims.height}" if dims else "N/A"
        
        grid_cfg = self.controller.grid_manager.config
        selected_seg = grid_cfg.selected_cell_id if grid_cfg.selected_cell_id else "None"
        if selected_seg == "None" and self.controller.custom_roi is not None:
            x1, y1, x2, y2 = self.controller.custom_roi
            selected_seg = f"Custom ROI ({x2-x1}x{y2-y1})"

        if self.controller.is_segment_view_active:
            mode_str = f"Segment View ({selected_seg})"
        elif grid_cfg.visible:
            total_regions = grid_cfg.rows * grid_cfg.cols
            mode_str = f"Grid {grid_cfg.preset_name} (S1-S{total_regions})"
        elif self.canvas.is_roi_mode:
            mode_str = "ROI Drawing Mode"
        else:
            mode_str = "Full View" if self.controller.current_mode == MODE_FULL_VIEW else self.controller.current_mode

        source_str = self.controller.current_source
        is_mirrored = self.controller.is_camera_mirrored
        
        fps_val = self.controller.measured_fps
        if source_str == SOURCE_CAMERA:
            fps_str = f"{fps_val:.1f}" if fps_val > 0 else "30.0"
        elif source_str == SOURCE_VIDEO:
            fps_str = f"{self.controller.video_manager.fps:.1f}"
        else:
            fps_str = "N/A"

        self.canvas.set_segment_view_active(self.controller.is_segment_view_active)
        self.status_panel.update_info(
            mode=mode_str,
            source=source_str,
            resolution=res_str,
            is_mirrored=is_mirrored,
            selected_segment=selected_seg,
            fps=fps_str
        )

    def _on_draw_roi_clicked(self):
        """Toggle ROI drawing mode on canvas."""
        active = not self.canvas.is_roi_mode
        self.canvas.set_roi_mode(active)
        self.controls_panel.update_roi_button_state(active)
        self.controller.set_roi_mode_active(active)
        self._update_status_display()

    def _on_roi_selected(self, x1: int, y1: int, x2: int, y2: int):
        """Handle ROI rectangle selection from canvas."""
        self.controller.set_custom_roi(x1, y1, x2, y2)
        self._update_status_display()

    def _on_roi_cleared(self):
        """Handle ROI clearing from canvas."""
        self.controller.clear_custom_roi()
        self._update_status_display()

    def _on_full_view_clicked(self):
        self.toggle_full_view_maximized()

    def _on_upload_clicked(self):
        filepath = DialogUtils.get_image_file(self)
        if filepath:
            self.controller.load_image(filepath)

    def _on_upload_video_clicked(self):
        filepath = DialogUtils.get_video_file(self)
        if filepath:
            self.controller.load_video(filepath)

    def _on_start_camera_clicked(self):
        self.controller.start_camera()

    def _on_stop_camera_clicked(self):
        self.controller.stop_camera()

    def _on_record_camera_clicked(self, enable: bool):
        if enable:
            save_path = DialogUtils.get_save_video_file(self)
            if save_path:
                self.controller.start_recording(save_path)
            else:
                self.controls_panel.update_recording_button_state(False)
        else:
            self.controller.stop_recording()

    def _on_reset_clicked(self):
        if self.is_full_view_maximized:
            self.toggle_full_view_maximized(False)
        self.canvas.clear_roi()
        self.canvas.set_roi_mode(False)
        self.controls_panel.update_roi_button_state(False)
        self.controller.clear_custom_roi()
        self.controller.reset_view()

    def closeEvent(self, event):
        """Ensure threads and camera connections stop safely on window exit."""
        self.controller.stop_camera()
        self.controller.stop_video()
        event.accept()
