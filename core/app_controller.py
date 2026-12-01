"""Central Application Controller for VisionGrid."""

from typing import Optional, Tuple, Dict, Any
import os
import numpy as np
from PySide6.QtCore import QObject, Signal

from core.constants import (
    MODE_FULL_VIEW, SOURCE_NONE, SOURCE_CAMERA, SOURCE_IMAGE, SOURCE_VIDEO,
    FILTER_NONE, PRESET_ORIGINAL, PRESET_CUSTOM, VIEW_ENHANCED, VIEW_ORIGINAL,
    HEATMAP_SHARPNESS, COLORMAP_JET, DETECTION_DEFAULT_CONF
)

from core.frame_state import FrameState
from core.camera_manager import CameraManager
from core.video_manager import VideoManager
from core.video_recorder import VideoRecorder
from core.image_loader import ImageLoader
from core.types import ImageDimensions
from segmentation.grid_manager import GridManager
from processing.image_processor import ImageProcessor
from analysis.uniformity_analyzer import UniformityAnalyzer
from analysis.heatmap_generator import HeatmapGenerator
from processing.object_detector import ObjectDetector


class AppController(QObject):
    """Coordinates frame updates, mode changes, camera feed, video input/playback, recording, filters, quality analysis, heatmaps, and object detection."""
    
    frame_updated = Signal()        # Emitted when a new frame is ready to render
    status_changed = Signal(str)    # Emitted with status messages
    source_changed = Signal(str)    # Emitted when source changes (CAMERA / IMAGE / VIDEO / NONE)
    mode_changed = Signal(str)      # Emitted when active mode changes
    mirror_changed = Signal(bool)    # Emitted when camera mirror state changes
    grid_updated = Signal()        # Emitted when grid segmentation settings change
    filter_changed = Signal(str, dict)  # Emitted when filter setting changes (filter_type, params)
    preset_changed = Signal(str, dict)  # Emitted when enhancement preset changes (preset_name, params)
    view_mode_changed = Signal(str)     # Emitted when view comparison mode changes (VIEW_ENHANCED / VIEW_ORIGINAL)
    heatmap_updated = Signal(bool, str) # Emitted when heatmap state changes (is_active, metric_name)
    detection_updated = Signal(dict)    # Emitted when object detection state/results update (summary_dict)
    recording_changed = Signal(bool, str) # Emitted when recording state changes (is_recording, filepath)
    quality_analysis_updated = Signal(dict, dict, dict, dict)  # Emits (global_metrics, selected_segment_metrics, uniformity_metrics, comparative_metrics)


    def __init__(self):
        super().__init__()
        self.frame_state = FrameState()
        self.camera_manager = CameraManager()
        self.video_manager = VideoManager(self)
        self.video_recorder = VideoRecorder(self)
        self.grid_manager = GridManager(3, 3)

        self.current_mode = MODE_FULL_VIEW
        self.current_source = SOURCE_NONE
        self.is_camera_mirrored: bool = False  # Default: Natural / Non-Mirrored View
        self.active_filepath: Optional[str] = None
        self.is_segment_view_active: bool = False  # True when inspecting a single enlarged segment

        # Filter & Enhancement state (Phases 4A & 5)
        self.active_filter_type: str = FILTER_NONE
        self.active_filter_params: Dict[str, Any] = {}
        self.active_preset_name: str = PRESET_ORIGINAL
        self.active_preset_params: Dict[str, Any] = {}
        self.current_view_mode: str = VIEW_ENHANCED  # Default: ENHANCED view

        # Heatmap state (Phase 6)
        self.is_heatmap_active: bool = False
        self.active_heatmap_metric: str = HEATMAP_SHARPNESS
        self.active_heatmap_palette: str = COLORMAP_JET
        self.active_heatmap_opacity: float = 0.45

        # Object Detection state (Phase 7)
        self.is_detection_active: bool = False
        self.active_detection_conf: float = DETECTION_DEFAULT_CONF
        self.latest_detections: List[Dict[str, Any]] = []
        self.latest_detection_summary: Dict[str, Any] = {"active": False, "count": 0, "classes": [], "max_conf": 0.0, "selected_region_objects": []}

        # ROI state
        self.is_roi_mode_active: bool = False
        self.is_roi_enabled: bool = True
        self.is_roi_zoom_active: bool = False
        self.custom_roi: Optional[Tuple[int, int, int, int]] = None

        # Real-time FPS & throttling counters
        self.measured_fps: float = 0.0
        self._fps_frame_count: int = 0
        import time
        self._fps_last_time: float = time.time()
        self._frame_counter: int = 0

        # Wire video manager frame emission
        self.video_manager.frame_tick.connect(self._on_video_frame)
        
        # Wire video recorder signals
        self.video_recorder.recording_started.connect(lambda path: self.recording_changed.emit(True, path))
        self.video_recorder.recording_stopped.connect(lambda path: self.recording_changed.emit(False, path or ""))

    def set_camera_mirror(self, enabled: bool):
        """Toggles horizontal mirror mode for live camera feed."""
        self.is_camera_mirrored = enabled
        self.camera_manager.set_mirror(enabled)
        self.mirror_changed.emit(enabled)
        state_str = "ON (Mirrored)" if enabled else "OFF (Natural View)"
        self.status_changed.emit(f"Camera Mirror: {state_str}")

    def enter_segment_view(self, cell_id: Optional[str] = None) -> bool:
        """Enters Segment Full View for the selected spatial cell ID."""
        if not self.frame_state.has_frame:
            self.status_changed.emit("No active image, camera, or video feed to inspect.")
            return False

        if cell_id:
            self.grid_manager.select_cell_by_id(cell_id)

        selected_id = self.grid_manager.config.selected_cell_id
        if not selected_id:
            self.grid_manager.select_cell_by_id("S1")
            selected_id = "S1"

        self.is_segment_view_active = True
        self.status_changed.emit(f"Segment View: Displaying enlarged spatial region {selected_id} (Press ESC or click Exit Segment View).")
        self.grid_updated.emit()
        self._apply_overlays_and_emit()
        return True

    def exit_segment_view(self):
        """Exits Segment Full View and restores complete frame display with grid overlay."""
        self.is_segment_view_active = False
        selected_id = self.grid_manager.config.selected_cell_id
        sel_str = f" (Selected: {selected_id})" if selected_id else ""
        self.status_changed.emit(f"Exited Segment View. Returned to grid segmentation{sel_str}.")
        self.grid_updated.emit()
        self._apply_overlays_and_emit()

    # --- Live Camera Operations ---

    def start_camera(self, camera_index: int = 0):
        """Starts live camera feed."""
        self.stop_video()
        self.status_changed.emit("Initializing live camera...")
        success = self.camera_manager.start_camera(
            camera_index=camera_index,
            on_frame=self._on_camera_frame,
            on_error=self._on_camera_error,
            mirror=self.is_camera_mirrored
        )
        if success:
            self.current_source = SOURCE_CAMERA
            self.active_filepath = None
            self.source_changed.emit(SOURCE_CAMERA)
            self.status_changed.emit("Live camera active.")

    def stop_camera(self):
        """Stops live camera feed safely."""
        if self.video_recorder.is_recording:
            self.stop_recording()

        if self.camera_manager.is_active():
            self.camera_manager.stop_camera()
            self.status_changed.emit("Camera stopped.")
            if self.current_source == SOURCE_CAMERA:
                self.current_source = SOURCE_NONE
                self.source_changed.emit(SOURCE_NONE)

    def _on_camera_frame(self, frame: np.ndarray):
        """Callback when camera thread emits a new frame with acknowledgement to prevent queue backlog."""
        try:
            if self.video_recorder.is_recording:
                self.video_recorder.write_frame(frame)
            self._process_and_update_frame(frame)
        finally:
            self.camera_manager.notify_frame_processed()

    def _on_camera_error(self, error_msg: str):
        """Callback when camera error occurs."""
        self.stop_camera()
        self.status_changed.emit(f"Camera Error: {error_msg}")

    # --- Live Camera MP4 Video Recording ---

    def start_recording(self, save_filepath: str) -> bool:
        """Starts recording active feed into an MP4 file."""
        if not self.frame_state.has_frame:
            self.status_changed.emit("Recording requires an active frame feed.")
            return False

        dims = self.get_image_dimensions()
        if not dims:
            return False

        success = self.video_recorder.start_recording(save_filepath, dims.width, dims.height, fps=30.0)
        if success:
            self.status_changed.emit(f"Recording started → {save_filepath}")
        else:
            self.status_changed.emit(f"Failed to initialize video recording output.")
        return success


    def stop_recording(self) -> Optional[str]:
        """Stops live camera recording safely."""
        path = self.video_recorder.stop_recording()
        if path:
            self.status_changed.emit(f"Recording saved successfully: {path}")
        return path

    # --- Static Image Loading ---

    def load_image(self, filepath: str) -> bool:
        """Loads a static image from disk."""
        self.stop_camera()
        self.stop_video()
        self.status_changed.emit(f"Loading image: {filepath}...")
        
        frame, error = ImageLoader.load_image(filepath)
        if error or frame is None:
            self.status_changed.emit(f"Failed to load image: {error}")
            return False

        self.current_source = SOURCE_IMAGE
        self.active_filepath = filepath
        self.source_changed.emit(SOURCE_IMAGE)
        self.status_changed.emit(f"Loaded image ({frame.shape[1]}x{frame.shape[0]}).")
        self._frame_counter = 0
        self._process_and_update_frame(frame)
        return True

    # --- Video File Input & Playback ---

    def load_video(self, filepath: str) -> bool:
        """Loads a video file for playback, grid segmentation, and ROI inspection."""
        self.stop_camera()
        self.status_changed.emit(f"Loading video: {filepath}...")

        success = self.video_manager.load_video(filepath)
        if not success:
            self.status_changed.emit(f"Failed to load video file: {filepath}")
            return False

        self.current_source = SOURCE_VIDEO
        self.active_filepath = filepath
        self.source_changed.emit(SOURCE_VIDEO)
        self.status_changed.emit(f"Loaded video ({self.video_manager.width}x{self.video_manager.height} @ {self.video_manager.fps:.1f} FPS, {self.video_manager.total_frames} frames).")
        self._frame_counter = 0
        return True

    def _on_video_frame(self, frame: np.ndarray):
        """Callback when VideoManager emits a sequential video frame."""
        self._process_and_update_frame(frame)

    def play_video(self):
        if self.current_source == SOURCE_VIDEO:
            self.video_manager.play()
            self.status_changed.emit("Video playing.")

    def pause_video(self):
        if self.current_source == SOURCE_VIDEO:
            self.video_manager.pause()
            self.status_changed.emit("Video paused.")
            self._frame_counter = 0
            self._apply_overlays_and_emit()

    def toggle_video_play(self) -> bool:
        if self.current_source == SOURCE_VIDEO:
            is_playing = self.video_manager.toggle_play()
            msg = "Video playing." if is_playing else "Video paused."
            self.status_changed.emit(msg)
            self._frame_counter = 0
            if not is_playing:
                self._apply_overlays_and_emit()
            return is_playing
        return False

    def stop_video(self):
        if self.current_source == SOURCE_VIDEO:
            self.video_manager.stop()
            self.status_changed.emit("Video stopped.")
            self._frame_counter = 0

    def seek_video(self, frame_idx: int):
        if self.current_source == SOURCE_VIDEO:
            self._frame_counter = 0
            self.video_manager.seek_frame(frame_idx)

    def step_video_forward(self):
        if self.current_source == SOURCE_VIDEO:
            self._frame_counter = 0
            self.video_manager.step_forward()

    def step_video_backward(self):
        if self.current_source == SOURCE_VIDEO:
            self._frame_counter = 0
            self.video_manager.step_backward()

    # --- Phase 4A & Phase 5 Image Processing & Enhancement Filters ---

    def apply_filter(self, filter_type: str, params: Optional[Dict[str, Any]] = None):
        """Applies filter to active frame state and stores active filter settings."""
        self.active_preset_name = PRESET_CUSTOM if filter_type != FILTER_NONE else PRESET_ORIGINAL
        self.active_filter_type = filter_type
        self.active_filter_params = params or {}
        self.filter_changed.emit(self.active_filter_type, self.active_filter_params)
        self.status_changed.emit(f"Filter Applied: {filter_type}")

        if self.frame_state.original_frame is not None:
            self._frame_counter = 0
            self._process_and_update_frame(self.frame_state.original_frame)

    def apply_preset(self, preset_name: str, params: Optional[Dict[str, Any]] = None):
        """Applies research multi-stage enhancement preset (Low-Quality Webcam, Low-Light, etc.)."""
        self.active_preset_name = preset_name
        self.active_preset_params = params or {}
        self.preset_changed.emit(preset_name, self.active_preset_params)
        self.status_changed.emit(f"Enhancement Preset Applied: {preset_name}")

        if self.frame_state.original_frame is not None:
            self._frame_counter = 0
            self._process_and_update_frame(self.frame_state.original_frame)

    def set_view_mode(self, view_mode: str):
        """Sets canvas view comparison mode (VIEW_ENHANCED vs VIEW_ORIGINAL)."""
        self.current_view_mode = view_mode
        self.view_mode_changed.emit(view_mode)
        self.status_changed.emit(f"View Mode Set: {view_mode}")
        self._frame_counter = 0
        self._apply_overlays_and_emit()

    def reset_processing(self):
        """Clears active filters/presets and restores original untouched frame state."""
        self.active_filter_type = FILTER_NONE
        self.active_filter_params = {}
        self.active_preset_name = PRESET_ORIGINAL
        self.active_preset_params = {}
        self.frame_state.reset_processing()
        self.filter_changed.emit(FILTER_NONE, {})
        self.preset_changed.emit(PRESET_ORIGINAL, {})
        self.status_changed.emit("Image processing & enhancement reset to original.")
        if self.frame_state.original_frame is not None:
            self._frame_counter = 0
            self._process_and_update_frame(self.frame_state.original_frame)

    def _process_and_update_frame(self, raw_frame: np.ndarray):
        """Non-destructive frame state processor pipeline."""
        self.frame_state.set_original_frame(raw_frame)
        
        # Apply active research preset or individual filter non-destructively
        if self.active_preset_name != PRESET_ORIGINAL and self.active_preset_name != PRESET_CUSTOM:
            processed = ImageProcessor.apply_preset(raw_frame, self.active_preset_name, self.active_preset_params)
            self.frame_state.set_processed_frame(processed)
        elif self.active_filter_type != FILTER_NONE:
            processed = ImageProcessor.apply_filter(raw_frame, self.active_filter_type, self.active_filter_params)
            self.frame_state.set_processed_frame(processed)
        else:
            # Optimization: Avoid unnecessary deep copy when no filter/preset is active
            self.frame_state.set_processed_frame(raw_frame)

        self._apply_overlays_and_emit()

    # --- Phase 6 Quality Heatmaps ---

    def set_heatmap_active(self, active: bool):
        """Toggles spatial quality heatmap overlay ON/OFF."""
        self.is_heatmap_active = active
        self.heatmap_updated.emit(self.is_heatmap_active, self.active_heatmap_metric)
        state_str = "ON" if active else "OFF"
        self.status_changed.emit(f"Quality Heatmaps: {state_str} ({self.active_heatmap_metric}).")
        self._frame_counter = 0
        self._apply_overlays_and_emit()

    def set_heatmap_metric(self, metric_name: str):
        """Sets spatial quality metric for heatmap visualization (Brightness, Contrast, Sharpness, Noise, Exposure, Uniformity)."""
        self.active_heatmap_metric = metric_name
        self.status_changed.emit(f"Heatmap Metric Set: {metric_name}")
        if self.is_heatmap_active:
            self._frame_counter = 0
            self._apply_overlays_and_emit()

    def set_heatmap_palette(self, palette_name: str):
        """Sets color palette for heatmap overlay (Jet, Viridis, Hot, HSV)."""
        self.active_heatmap_palette = palette_name
        self.status_changed.emit(f"Heatmap Palette Set: {palette_name}")
        if self.is_heatmap_active:
            self._frame_counter = 0
            self._apply_overlays_and_emit()

    def set_heatmap_opacity(self, opacity: float):
        """Sets heatmap overlay alpha-blend opacity (0.1 to 1.0)."""
        self.active_heatmap_opacity = opacity
        if self.is_heatmap_active:
            self._frame_counter = 0
            self._apply_overlays_and_emit()

    def clear_heatmap(self):
        """Disables and clears active quality heatmap overlay."""
        self.is_heatmap_active = False
        self.heatmap_updated.emit(False, self.active_heatmap_metric)
        self.status_changed.emit("Quality Heatmaps cleared.")
        self._frame_counter = 0
        self._apply_overlays_and_emit()

    # --- Phase 7 Object Detection ---

    def set_detection_active(self, active: bool):
        """Toggles YOLO object detection ON/OFF."""
        self.is_detection_active = active
        status_text = "ON" if active else "OFF"
        self.status_changed.emit(f"Object Detection: {status_text}")
        if not active:
            self.latest_detections = []
            self.latest_detection_summary = {"active": False, "count": 0, "classes": [], "max_conf": 0.0, "selected_region_objects": []}
            self.detection_updated.emit(self.latest_detection_summary)
        self._frame_counter = 0
        self._apply_overlays_and_emit()

    def set_detection_conf(self, conf: float):
        """Sets object detection confidence threshold (0.25 to 0.90)."""
        self.active_detection_conf = conf
        self.status_changed.emit(f"Detection Confidence Threshold: {int(conf * 100)}%")
        if self.is_detection_active:
            self._frame_counter = 0
            self._apply_overlays_and_emit()

    def clear_detections(self):
        """Disables object detection and clears active detection overlays."""
        self.is_detection_active = False
        self.latest_detections = []
        self.latest_detection_summary = {"active": False, "count": 0, "classes": [], "max_conf": 0.0, "selected_region_objects": []}
        self.detection_updated.emit(self.latest_detection_summary)
        self.status_changed.emit("Object Detections cleared.")
        self._frame_counter = 0
        self._apply_overlays_and_emit()

    # --- Grid & Overlay Rendering ---

    def get_selected_segment_bounds(self) -> Optional[tuple]:
        """Returns (x_min, y_min, x_max, y_max) tuple for the active segment in current image dimensions."""
        dims = self.get_image_dimensions()
        if not dims:
            return None
        cell = self.grid_manager.get_selected_cell(dims.width, dims.height)
        if cell:
            return (cell.x_min, cell.y_min, cell.x_max, cell.y_max)
        return None

    def get_selected_segment_roi(self) -> Optional[np.ndarray]:
        """Returns cropped numpy RGB array of the currently selected segment."""
        if not self.frame_state.has_frame:
            return None
        base_frame = self.frame_state.processed_frame if self.current_view_mode == VIEW_ENHANCED else self.frame_state.original_frame
        if base_frame is None:
            return None
        return self.grid_manager.extract_cell_roi(base_frame)

    def _apply_overlays_and_emit(self):
        """Applies active temporary visual overlays (heatmap, object detection, grid, segment view, view mode badge) to display_frame and emits frame_updated."""
        if not self.frame_state.has_frame:
            return

        self._frame_counter += 1
        is_live = (self.current_source == SOURCE_CAMERA) or (self.current_source == SOURCE_VIDEO and self.video_manager.is_playing)
        
        # Base frame depends on active View Comparison Mode (ENHANCED vs ORIGINAL)
        if self.current_view_mode == VIEW_ORIGINAL and self.frame_state.original_frame is not None:
            base_frame = self.frame_state.original_frame.copy()
        else:
            base_frame = self.frame_state.processed_frame.copy() if self.frame_state.processed_frame is not None else None

        if base_frame is None:
            return

        # 1. Render Phase 6 Quality Heatmap Overlay if active
        if self.is_heatmap_active and self.grid_manager.config.rows > 0 and self.grid_manager.config.cols > 0:
            base_frame, _ = HeatmapGenerator.generate_heatmap_overlay(
                base_frame,
                self.grid_manager,
                metric_name=self.active_heatmap_metric,
                palette_name=self.active_heatmap_palette,
                opacity=self.active_heatmap_opacity
            )

        # 2. Render Phase 7 Object Detection Overlay if active
        if self.is_detection_active:
            # Throttle detection inference during live camera/video preview
            if not is_live or (self._frame_counter % 5 == 1) or not self.latest_detections:
                raw_dets = ObjectDetector.detect(base_frame, self.active_detection_conf)
                self.latest_detections = raw_dets
            else:
                raw_dets = self.latest_detections

            selected_cell = self.grid_manager.config.selected_cell_id
            base_frame, summary = ObjectDetector.render_detection_overlay(
                base_frame,
                raw_dets,
                grid_manager=self.grid_manager,
                selected_cell_id=selected_cell,
                is_mirrored=self.is_camera_mirrored
            )
            self.latest_detection_summary = summary
            if not is_live or (self._frame_counter % 5 == 1):
                self.detection_updated.emit(summary)

        h, w = base_frame.shape[:2]

        if self.is_roi_zoom_active and self.is_roi_enabled and self.custom_roi is not None:
            # ROI Zoom Mode: Crop only the selected ROI region to fill viewing canvas
            roi_crop = self.get_custom_roi_frame()
            if roi_crop is not None and roi_crop.size > 0:
                import cv2
                mode_tag = "ORIGINAL" if self.current_view_mode == VIEW_ORIGINAL else "ENHANCED"
                badge_text = f"ROI ZOOM [{roi_crop.shape[1]}x{roi_crop.shape[0]}] [{mode_tag}]"
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = max(0.4, min(roi_crop.shape[1], roi_crop.shape[0]) / 250.0)

                thickness = max(1, int(font_scale * 2))
                text_size = cv2.getTextSize(badge_text, font, font_scale, thickness)[0]
                
                cv2.rectangle(roi_crop, (6, 6), (14 + text_size[0], 14 + text_size[1]), (15, 23, 42), -1)
                cv2.rectangle(roi_crop, (6, 6), (14 + text_size[0], 14 + text_size[1]), (56, 189, 248), 1)
                cv2.putText(roi_crop, badge_text, (10, 10 + text_size[1]), font, font_scale, (56, 189, 248), thickness, cv2.LINE_AA)

                self.frame_state.update_display_frame(roi_crop)
            else:
                self.frame_state.update_display_frame(base_frame)
        elif self.is_segment_view_active:
            # Segment Full View: Crop only the selected spatial cell region
            cell = self.grid_manager.get_selected_cell(w, h)
            if cell:
                cropped = self.grid_manager.extract_cell_roi(base_frame, cell.cell_id)
                if cropped is not None:
                    import cv2
                    mode_tag = "ORIGINAL" if self.current_view_mode == VIEW_ORIGINAL else "ENHANCED"
                    badge_text = f"SEGMENT {cell.cell_id} [{mode_tag} VIEW]"
                    font = cv2.FONT_HERSHEY_SIMPLEX
                    font_scale = max(0.4, min(cropped.shape[1], cropped.shape[0]) / 250.0)

                    thickness = max(1, int(font_scale * 2))
                    text_size = cv2.getTextSize(badge_text, font, font_scale, thickness)[0]
                    
                    cv2.rectangle(cropped, (6, 6), (14 + text_size[0], 14 + text_size[1]), (15, 23, 42), -1)
                    cv2.rectangle(cropped, (6, 6), (14 + text_size[0], 14 + text_size[1]), (245, 158, 11), 1)
                    cv2.putText(cropped, badge_text, (10, 10 + text_size[1]), font, font_scale, (251, 191, 36), thickness, cv2.LINE_AA)

                    self.frame_state.update_display_frame(cropped)
                else:
                    self.frame_state.update_display_frame(base_frame)
            else:
                self.frame_state.update_display_frame(base_frame)
        elif self.grid_manager.is_visible:
            overlay = self.grid_manager.draw_overlay(base_frame)
            self.frame_state.update_display_frame(overlay)
        else:
            self.frame_state.update_display_frame(base_frame)

        self.frame_updated.emit()

        # Quality analysis throttling:
        # Calculate full quality analysis on static images, paused/seeked video, or every 10 frames for live streams
        if not is_live or (self._frame_counter % 10 == 1):
            self.run_quality_analysis()

    def set_roi_enabled(self, enabled: bool):
        self.is_roi_enabled = enabled
        state_str = "ON" if enabled else "OFF"
        self.status_changed.emit(f"ROI System: {state_str}")
        self._apply_overlays_and_emit()

    def enter_roi_zoom(self) -> bool:
        if not self.frame_state.has_frame or self.custom_roi is None:
            self.status_changed.emit("Zoom ROI requires an active Region of Interest selection.")
            return False
        self.is_roi_zoom_active = True
        self.status_changed.emit("ROI Zoom: Displaying enlarged Region of Interest.")
        self._apply_overlays_and_emit()
        return True

    def exit_roi_zoom(self):
        self.is_roi_zoom_active = False
        self.status_changed.emit("Exited ROI Zoom. Returned to full canvas view.")
        self._apply_overlays_and_emit()

    def set_roi_mode_active(self, active: bool):
        self.is_roi_mode_active = active
        status_text = "ROI Mode: Click and drag on canvas to draw Region of Interest." if active else "Exited ROI Mode."
        self.status_changed.emit(status_text)
        self._apply_overlays_and_emit()

    def set_custom_roi(self, x1: int, y1: int, x2: int, y2: int):
        self.custom_roi = (x1, y1, x2, y2)
        w = x2 - x1
        h = y2 - y1
        self.status_changed.emit(f"Region of Interest (ROI) set: [{w}x{h} px] at (x:{x1}, y:{y1}).")
        self._apply_overlays_and_emit()

    def clear_custom_roi(self):
        self.custom_roi = None
        self.is_roi_zoom_active = False
        self.status_changed.emit("Region of Interest (ROI) cleared.")
        self._apply_overlays_and_emit()

    def get_custom_roi_frame(self) -> Optional[np.ndarray]:
        if not self.frame_state.has_frame or self.custom_roi is None:
            return None
        base_frame = self.frame_state.processed_frame if self.current_view_mode == VIEW_ENHANCED else self.frame_state.original_frame
        if base_frame is None:
            return None
        x1, y1, x2, y2 = self.custom_roi
        h, w = base_frame.shape[:2]
        x1 = max(0, min(w - 1, x1))
        y1 = max(0, min(h - 1, y1))
        x2 = max(x1 + 1, min(w, x2))
        y2 = max(y1 + 1, min(h, y2))
        return base_frame[y1:y2, x1:x2].copy()

    def run_quality_analysis(self) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
        """Non-destructive comparative image uniformity and quality analysis for current frame/grid."""
        if not self.frame_state.has_frame:
            return {}, {}, {}, {}

        base_frame = self.frame_state.processed_frame if self.frame_state.processed_frame is not None else self.frame_state.original_frame
        if base_frame is None:
            return {}, {}, {}, {}

        global_metrics = UniformityAnalyzer.analyze_full_frame(base_frame)
        
        selected_cell_id = self.grid_manager.config.selected_cell_id
        grid_analysis = UniformityAnalyzer.analyze_grid_segments(
            base_frame,
            self.grid_manager,
            selected_cell_id=selected_cell_id
        )

        selected_metrics = grid_analysis.get("selected_segment")
        if selected_metrics is None and self.is_roi_enabled and self.custom_roi is not None:
            roi_frame = self.get_custom_roi_frame()
            if roi_frame is not None and roi_frame.size > 0:
                selected_metrics = UniformityAnalyzer.analyze_full_frame(roi_frame)
                selected_metrics["cell_id"] = f"Custom ROI ({roi_frame.shape[1]}x{roi_frame.shape[0]})"

        uniformity_metrics = grid_analysis.get("uniformity")

        # Comparative analysis comparing Original vs Enhanced frame state
        comparative_metrics = UniformityAnalyzer.analyze_comparative(
            self.frame_state.original_frame,
            self.frame_state.processed_frame
        )

        self.quality_analysis_updated.emit(
            global_metrics,
            selected_metrics or {},
            uniformity_metrics or {},
            comparative_metrics
        )
        return global_metrics, selected_metrics or {}, uniformity_metrics or {}, comparative_metrics



    def set_grid_preset(self, preset: str):
        self.grid_manager.set_preset(preset)
        self.grid_manager.show_grid()
        self.status_changed.emit(f"Grid Segmentation: Set to {preset} ({self.grid_manager.config.rows * self.grid_manager.config.cols} regions).")
        self.grid_updated.emit()
        self._apply_overlays_and_emit()

    def set_custom_grid(self, rows: int, cols: int):
        self.grid_manager.set_custom(rows, cols)
        self.grid_manager.show_grid()
        self.status_changed.emit(f"Grid Segmentation: Set to Custom {rows}x{cols} ({rows * cols} regions).")
        self.grid_updated.emit()
        self._apply_overlays_and_emit()

    def show_grid(self):
        self.grid_manager.show_grid()
        self.status_changed.emit("Grid Overlay: Shown")
        self.grid_updated.emit()
        self._apply_overlays_and_emit()

    def hide_grid(self):
        self.grid_manager.hide_grid()
        self.status_changed.emit("Grid Overlay: Hidden")
        self.grid_updated.emit()
        self._apply_overlays_and_emit()

    def toggle_grid(self) -> bool:
        is_visible = self.grid_manager.toggle_grid()
        state_str = "Shown" if is_visible else "Hidden"
        self.status_changed.emit(f"Grid Overlay: {state_str}")
        self.grid_updated.emit()
        self._apply_overlays_and_emit()
        return is_visible

    def clear_grid(self):
        self.grid_manager.clear_grid()
        self.status_changed.emit("Grid Overlay cleared.")
        self.grid_updated.emit()
        self._apply_overlays_and_emit()

    def select_segment_at_pixel(self, x: int, y: int):
        if not self.frame_state.has_frame:
            return
        dims = self.get_image_dimensions()
        if not dims:
            return
        
        if not self.grid_manager.is_visible:
            self.grid_manager.show_grid()

        selected_cell = self.grid_manager.select_cell_at_pos(x, y, dims.width, dims.height)
        if selected_cell:
            msg = f"Selected Segment {selected_cell.cell_id} (Row {selected_cell.row + 1}, Col {selected_cell.col + 1} | Bounds: x:[{selected_cell.x_min}-{selected_cell.x_max}], y:[{selected_cell.y_min}-{selected_cell.y_max}])."
            self.status_changed.emit(msg)
            self.grid_updated.emit()
            self._apply_overlays_and_emit()

    def reset_view(self):
        """Resets processing back to original frame, clears grid, and returns to Full View mode."""
        self.grid_manager.clear_grid()
        self.reset_processing()
        self.set_mode(MODE_FULL_VIEW)
        self.status_changed.emit("View reset to original full image.")
        self.grid_updated.emit()
        self._apply_overlays_and_emit()

    def set_mode(self, mode: str):
        self.current_mode = mode
        self.mode_changed.emit(mode)

    def get_image_dimensions(self) -> Optional[ImageDimensions]:
        frame = self.frame_state.original_frame
        if frame is not None:
            return ImageDimensions(width=frame.shape[1], height=frame.shape[0], channels=frame.shape[2])
        return None
