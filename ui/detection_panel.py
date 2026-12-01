"""Object Detection sub-toolbar widget for VisionGrid (Phase 7).
Provides Objects ON/OFF toggle, confidence threshold slider (25% to 90%),
detector status label, and Clear Detections controls.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout, QSlider, QLabel, QPushButton, QFrame

from core.constants import DETECTION_DEFAULT_CONF


class DetectionPanel(QWidget):
    """Sub-toolbar for non-destructive Phase 7 Object Detection configuration."""

    detection_toggled = Signal(bool)       # Emits is_active
    confidence_changed = Signal(float)     # Emits threshold (0.25 to 0.90)
    clear_requested = Signal()          # Emits signal to clear detections

    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_active: bool = False
        self.current_confidence: float = DETECTION_DEFAULT_CONF

        self.setStyleSheet("""
            QWidget {
                background-color: #0f172a;
                border-top: 1px solid #1e293b;
            }
            QPushButton {
                background-color: #1e293b;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: 600;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #334155;
                border-color: #38bdf8;
                color: #ffffff;
            }
            QPushButton#btn_toggle {
                background-color: #1e293b;
                border-color: #334155;
                color: #cbd5e1;
                font-weight: bold;
            }
            QPushButton#btn_clear {
                background-color: #991b1b;
                border-color: #ef4444;
                color: #ffffff;
            }
            QPushButton#btn_clear:hover {
                background-color: #b91c1c;
            }
            QSlider::groove:horizontal {
                border: 1px solid #334155;
                height: 6px;
                background: #1e293b;
                border-radius: 3px;
            }
            QSlider::sub-page:horizontal {
                background: #0284c7;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #f8fafc;
                border: 2px solid #38bdf8;
                width: 14px;
                margin-top: -5px;
                margin-bottom: -5px;
                border-radius: 7px;
            }
            QLabel {
                font-size: 11px;
                color: #cbd5e1;
                font-weight: 600;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(10)

        # Toggle Button
        self.btn_toggle = QPushButton("● Objects: OFF")
        self.btn_toggle.setObjectName("btn_toggle")
        self.btn_toggle.setToolTip("Toggle YOLO Object Detection ON/OFF")
        self.btn_toggle.clicked.connect(self._on_toggle_clicked)

        # Separator
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.VLine)
        sep1.setStyleSheet("color: #334155;")

        # Confidence Slider
        lbl_conf = QLabel("Confidence:")
        self.lbl_conf_val = QLabel(f"{int(DETECTION_DEFAULT_CONF * 100)}%")
        self.slider_conf = QSlider(Qt.Orientation.Horizontal)
        self.slider_conf.setRange(25, 90)
        self.slider_conf.setValue(int(DETECTION_DEFAULT_CONF * 100))
        self.slider_conf.valueChanged.connect(self._on_conf_changed)

        # Separator 2
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.VLine)
        sep2.setStyleSheet("color: #334155;")

        # Model Status Label
        self.lbl_status = QLabel("Detector: Initializing...")
        self.lbl_status.setStyleSheet("color: #38bdf8; font-weight: bold;")

        # Clear Button
        self.btn_clear = QPushButton("Clear Detections")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.clicked.connect(self._on_clear_clicked)

        layout.addWidget(self.btn_toggle)
        layout.addWidget(sep1)
        layout.addWidget(lbl_conf)
        layout.addWidget(self.slider_conf, stretch=1)
        layout.addWidget(self.lbl_conf_val)
        layout.addWidget(sep2)
        layout.addWidget(self.lbl_status)
        layout.addWidget(self.btn_clear)

        self.update_detector_status()

    def update_detector_status(self):
        """Refreshes status label based on ObjectDetector engine availability."""
        from processing.object_detector import ObjectDetector
        is_avail, status_str = ObjectDetector.get_status_info()
        self.lbl_status.setText(f"Detector: {status_str}")
        if is_avail:
            self.lbl_status.setStyleSheet("color: #22c55e; font-weight: bold;")
        else:
            self.lbl_status.setStyleSheet("color: #f59e0b; font-weight: bold;")

    def _on_toggle_clicked(self):

        self.is_active = not self.is_active
        self._update_toggle_style()
        self.detection_toggled.emit(self.is_active)

    def set_active_state(self, active: bool):
        self.is_active = active
        self._update_toggle_style()

    def set_detector_status(self, status_text: str):
        self.lbl_status.setText(f"Detector: {status_text}")

    def _update_toggle_style(self):
        if self.is_active:
            self.btn_toggle.setText("● Objects: ON")
            self.btn_toggle.setStyleSheet("background-color: #0284c7; border-color: #38bdf8; color: #ffffff; font-weight: bold;")
        else:
            self.btn_toggle.setText("● Objects: OFF")
            self.btn_toggle.setStyleSheet("background-color: #1e293b; border-color: #334155; color: #cbd5e1; font-weight: bold;")

    def _on_conf_changed(self, value: int):
        self.current_confidence = value / 100.0
        self.lbl_conf_val.setText(f"{value}%")
        self.confidence_changed.emit(self.current_confidence)

    def _on_clear_clicked(self):
        self.is_active = False
        self._update_toggle_style()
        self.clear_requested.emit()
