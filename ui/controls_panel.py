"""Bottom navigation & action control panel for VisionGrid."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QFrame, QSizePolicy


class ControlsPanel(QWidget):
    """Bottom navigation panel containing primary feature trigger buttons."""

    # Signals for parent window/controller
    full_view_clicked = Signal()
    upload_clicked = Signal()
    upload_video_clicked = Signal()
    start_camera_clicked = Signal()
    stop_camera_clicked = Signal()
    record_camera_clicked = Signal(bool)  # Emits True when starting recording, False when stopping
    mirror_camera_clicked = Signal(bool)
    reset_clicked = Signal()
    exit_clicked = Signal()

    # Feature phase signals
    segmentation_clicked = Signal()
    draw_roi_clicked = Signal()
    processing_clicked = Signal()
    uniformity_clicked = Signal()
    heatmaps_clicked = Signal()
    objects_clicked = Signal()


    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_mirrored = False
        self.is_recording = False
        self.is_roi_active = False
        self.setStyleSheet("""
            QWidget {
                background-color: #0f172a;
                border-top: 2px solid #1e293b;
            }
            QPushButton {
                background-color: #1e293b;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 5px;
                padding: 7px 12px;
                font-weight: 600;
                font-size: 11px;
                min-height: 32px;
            }
            QPushButton:hover {
                background-color: #334155;
                border-color: #38bdf8;
                color: #ffffff;
            }
            QPushButton:pressed {
                background-color: #0284c7;
            }
            QPushButton:disabled {
                background-color: #161e2e;
                color: #64748b;
                border-color: #1e293b;
            }
            QPushButton#btn_primary {
                background-color: #0284c7;
                border-color: #38bdf8;
                color: #ffffff;
            }
            QPushButton#btn_primary:hover {
                background-color: #0369a1;
            }
            QPushButton#btn_toggle_on {
                background-color: #0d9488;
                border-color: #2dd4bf;
                color: #ffffff;
            }
            QPushButton#btn_toggle_on:hover {
                background-color: #0f766e;
            }
            QPushButton#btn_rec_on {
                background-color: #991b1b;
                border-color: #ef4444;
                color: #ffffff;
            }
            QPushButton#btn_rec_on:hover {
                background-color: #b91c1c;
            }
            QPushButton#btn_danger {
                background-color: #991b1b;
                border-color: #ef4444;
                color: #ffffff;
            }
            QPushButton#btn_danger:hover {
                background-color: #b91c1c;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(6)

        # Primary Input Controls
        self.btn_full_view = QPushButton("Full View")
        self.btn_full_view.setObjectName("btn_primary")
        self.btn_full_view.setToolTip("Show complete image/camera/video feed clearly")
        self.btn_full_view.clicked.connect(self.full_view_clicked.emit)

        self.btn_upload = QPushButton("Upload Image")
        self.btn_upload.setToolTip("Upload a static image file (JPG, PNG, BMP, WebP)")
        self.btn_upload.clicked.connect(self.upload_clicked.emit)

        self.btn_upload_video = QPushButton("Upload Video")
        self.btn_upload_video.setToolTip("Upload a video file (MP4, AVI, MOV, MKV, WebM)")
        self.btn_upload_video.clicked.connect(self.upload_video_clicked.emit)

        self.btn_start_cam = QPushButton("Start Camera")
        self.btn_start_cam.setToolTip("Start live webcam input")
        self.btn_start_cam.clicked.connect(self.start_camera_clicked.emit)

        self.btn_stop_cam = QPushButton("Stop Camera")
        self.btn_stop_cam.setToolTip("Stop active webcam feed")
        self.btn_stop_cam.clicked.connect(self.stop_camera_clicked.emit)
        self.btn_stop_cam.setEnabled(False)

        self.btn_record_cam = QPushButton("● Record")
        self.btn_record_cam.setToolTip("Record live camera feed into an MP4 video file")
        self.btn_record_cam.setEnabled(False)
        self.btn_record_cam.clicked.connect(self._on_toggle_record)

        self.btn_mirror_cam = QPushButton("Mirror: OFF")
        self.btn_mirror_cam.setToolTip("Toggle camera feed mirror mode (Default: OFF / Natural View)")
        self.btn_mirror_cam.clicked.connect(self._on_toggle_mirror)

        # Separator 1
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.VLine)
        sep1.setFrameShadow(QFrame.Shadow.Sunken)
        sep1.setStyleSheet("color: #334155;")

        # Feature Buttons
        self.btn_seg = QPushButton("Segmentation")
        self.btn_seg.setEnabled(True)
        self.btn_seg.setToolTip("Grid-Based Spatial Segmentation (2x2, 3x3, 4x4, Custom S1..Sn)")
        self.btn_seg.clicked.connect(self.segmentation_clicked.emit)

        self.btn_proc = QPushButton("Processing")
        self.btn_proc.setEnabled(True)
        self.btn_proc.setToolTip("Image & Video Processing Filters (Brightness, Contrast, Blur, Sharpen, CLAHE)")
        self.btn_proc.clicked.connect(self.processing_clicked.emit)

        self.btn_roi = QPushButton("ROI")
        self.btn_roi.setEnabled(True)
        self.btn_roi.setToolTip("Interactive Region of Interest Drawing & Focused Analysis")
        self.btn_roi.clicked.connect(self.draw_roi_clicked.emit)

        self.btn_heatmaps = QPushButton("Heatmaps")
        self.btn_heatmaps.setEnabled(True)
        self.btn_heatmaps.setToolTip("Spatial Quality Heatmaps (Brightness, Contrast, Sharpness, Noise, Exposure, Uniformity overlays)")
        self.btn_heatmaps.clicked.connect(self.heatmaps_clicked.emit)

        self.btn_obj = QPushButton("Objects")
        self.btn_obj.setEnabled(True)
        self.btn_obj.setToolTip("Object Detection mapped to Grid S1-Sn")
        self.btn_obj.clicked.connect(self.objects_clicked.emit)

        # Separator 2
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.VLine)
        sep2.setFrameShadow(QFrame.Shadow.Sunken)
        sep2.setStyleSheet("color: #334155;")

        # Reset & Exit
        self.btn_reset = QPushButton("Reset")
        self.btn_reset.setToolTip("Reset canvas, ROI, and view back to untouched original")
        self.btn_reset.clicked.connect(self.reset_clicked.emit)

        self.btn_exit = QPushButton("Exit")
        self.btn_exit.setObjectName("btn_danger")
        self.btn_exit.setToolTip("Safely stop threads and exit application")
        self.btn_exit.clicked.connect(self.exit_clicked.emit)

        # Add to layout
        layout.addWidget(self.btn_full_view)
        layout.addWidget(self.btn_upload)
        layout.addWidget(self.btn_upload_video)
        layout.addWidget(self.btn_start_cam)
        layout.addWidget(self.btn_stop_cam)
        layout.addWidget(self.btn_record_cam)
        layout.addWidget(self.btn_mirror_cam)
        layout.addWidget(sep1)
        layout.addWidget(self.btn_seg)
        layout.addWidget(self.btn_proc)
        layout.addWidget(self.btn_roi)
        layout.addWidget(self.btn_heatmaps)
        layout.addWidget(self.btn_obj)
        layout.addWidget(sep2)
        layout.addWidget(self.btn_reset)
        layout.addWidget(self.btn_exit)

    def _on_toggle_mirror(self):
        self.is_mirrored = not self.is_mirrored
        self.update_mirror_button_state(self.is_mirrored)
        self.mirror_camera_clicked.emit(self.is_mirrored)

    def _on_toggle_record(self):
        self.is_recording = not self.is_recording
        self.update_recording_button_state(self.is_recording)
        self.record_camera_clicked.emit(self.is_recording)

    def update_mirror_button_state(self, is_mirrored: bool):
        self.is_mirrored = is_mirrored
        if is_mirrored:
            self.btn_mirror_cam.setText("Mirror: ON")
            self.btn_mirror_cam.setObjectName("btn_toggle_on")
        else:
            self.btn_mirror_cam.setText("Mirror: OFF")
            self.btn_mirror_cam.setObjectName("")
        self.btn_mirror_cam.setStyle(self.btn_mirror_cam.style())

    def update_recording_button_state(self, is_recording: bool):
        self.is_recording = is_recording
        if is_recording:
            self.btn_record_cam.setText("⏹ Stop Rec")
            self.btn_record_cam.setObjectName("btn_rec_on")
        else:
            self.btn_record_cam.setText("● Record")
            self.btn_record_cam.setObjectName("")
        self.btn_record_cam.setStyle(self.btn_record_cam.style())

    def update_roi_button_state(self, is_active: bool):
        self.is_roi_active = is_active
        if is_active:
            self.btn_roi.setText("ROI Mode")
            self.btn_roi.setObjectName("btn_toggle_on")
        else:
            self.btn_roi.setText("ROI")
            self.btn_roi.setObjectName("")
        self.btn_roi.setStyle(self.btn_roi.style())

    def set_camera_active_state(self, active: bool):
        self.btn_start_cam.setEnabled(not active)
        self.btn_stop_cam.setEnabled(active)
        self.btn_record_cam.setEnabled(active)
        if not active and self.is_recording:
            self.update_recording_button_state(False)

