"""ROI Sub-Toolbar widget for VisionGrid UI.
Provides ROI ON/OFF toggle, Draw ROI, Clear ROI, Zoom ROI, Reset Zoom, and ROI Fullscreen controls.
"""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QFrame


class RoiPanel(QWidget):
    """Sub-toolbar for Region of Interest (ROI) controls."""

    roi_toggle_clicked = Signal(bool)     # Emits is_enabled
    draw_roi_clicked = Signal()           # Signal to enter drawing mode
    clear_roi_clicked = Signal()          # Signal to clear ROI
    zoom_roi_clicked = Signal()           # Signal to zoom ROI to fill canvas
    reset_zoom_clicked = Signal()         # Signal to restore full canvas view
    roi_fullscreen_clicked = Signal()     # Signal to enter ROI fullscreen workspace

    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_roi_enabled: bool = True
        self.is_zoom_active: bool = False

        self.setStyleSheet("""
            QWidget {
                background-color: #0f172a;
                color: #f8fafc;
                border-top: 1px solid #1e293b;
            }
            QLabel {
                font-size: 12px;
                font-weight: 600;
                color: #38bdf8;
            }
            QPushButton {
                background-color: #1e293b;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 5px;
                padding: 6px 12px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #334155;
                border-color: #38bdf8;
                color: #ffffff;
            }
            QPushButton:pressed {
                background-color: #0284c7;
            }
            QPushButton#btn_active {
                background-color: #0d9488;
                border-color: #2dd4bf;
                color: #ffffff;
            }
            QPushButton#btn_zoom {
                background-color: #0284c7;
                border-color: #38bdf8;
                color: #ffffff;
            }
            QPushButton#btn_zoom:hover {
                background-color: #0369a1;
            }
            QPushButton#btn_clear {
                background-color: #991b1b;
                border-color: #ef4444;
                color: #ffffff;
            }
            QPushButton#btn_clear:hover {
                background-color: #b91c1c;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(8)

        # Title Label
        title = QLabel("ROI Controls:")
        layout.addWidget(title)

        # ROI ON/OFF Toggle
        self.btn_toggle = QPushButton("ROI: ON")
        self.btn_toggle.setObjectName("btn_active")
        self.btn_toggle.setToolTip("Toggle ROI overlay and analysis ON/OFF")
        self.btn_toggle.clicked.connect(self._on_toggle_clicked)
        layout.addWidget(self.btn_toggle)

        # Draw ROI
        self.btn_draw = QPushButton("Draw ROI")
        self.btn_draw.setToolTip("Click and drag on image/camera canvas to select Region of Interest")
        self.btn_draw.clicked.connect(self.draw_roi_clicked.emit)
        layout.addWidget(self.btn_draw)

        # Clear ROI
        self.btn_clear = QPushButton("Clear ROI")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.setToolTip("Remove current ROI selection and return to normal grid view")
        self.btn_clear.clicked.connect(self.clear_roi_clicked.emit)
        layout.addWidget(self.btn_clear)

        # Separator 1
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.VLine)
        sep1.setStyleSheet("color: #334155;")
        layout.addWidget(sep1)

        # Zoom ROI
        self.btn_zoom = QPushButton("Zoom ROI 🔍")
        self.btn_zoom.setObjectName("btn_zoom")
        self.btn_zoom.setToolTip("Expand selected ROI to fill main viewing canvas while preserving aspect ratio")
        self.btn_zoom.clicked.connect(self.zoom_roi_clicked.emit)
        layout.addWidget(self.btn_zoom)

        # Reset Zoom
        self.btn_reset_zoom = QPushButton("Reset Zoom")
        self.btn_reset_zoom.setToolTip("Return canvas display to full image/camera view")
        self.btn_reset_zoom.clicked.connect(self.reset_zoom_clicked.emit)
        layout.addWidget(self.btn_reset_zoom)

        # Separator 2
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.VLine)
        sep2.setStyleSheet("color: #334155;")
        layout.addWidget(sep2)

        # ROI Fullscreen
        self.btn_fullscreen = QPushButton("ROI Fullscreen ⛶")
        self.btn_fullscreen.setToolTip("Show only the selected ROI occupying the entire workspace viewing area")
        self.btn_fullscreen.clicked.connect(self.roi_fullscreen_clicked.emit)
        layout.addWidget(self.btn_fullscreen)

        layout.addStretch()

    def _on_toggle_clicked(self):
        self.is_roi_enabled = not self.is_roi_enabled
        self.update_toggle_state(self.is_roi_enabled)
        self.roi_toggle_clicked.emit(self.is_roi_enabled)

    def update_toggle_state(self, enabled: bool):
        self.is_roi_enabled = enabled
        if enabled:
            self.btn_toggle.setText("ROI: ON")
            self.btn_toggle.setObjectName("btn_active")
        else:
            self.btn_toggle.setText("ROI: OFF")
            self.btn_toggle.setObjectName("")
        self.btn_toggle.setStyle(self.btn_toggle.style())
