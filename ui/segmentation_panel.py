"""Segmentation Sub-Toolbar for Grid Control in VisionGrid PySide6 UI."""

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QPushButton, QLabel, QSpinBox, QFrame, QGroupBox
)


class SegmentationPanel(QWidget):
    """Grid segmentation control toolbar containing preset selectors, custom dimensions, and toggle controls."""

    preset_selected = Signal(str)            # Emits "2x2", "3x3", "4x4"
    custom_grid_requested = Signal(int, int) # Emits (rows, cols)
    show_grid_clicked = Signal()
    hide_grid_clicked = Signal()
    toggle_grid_clicked = Signal()
    clear_grid_clicked = Signal()
    view_segment_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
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
                background-color: #0284c7;
                border-color: #38bdf8;
                color: #ffffff;
            }
            QPushButton#btn_show {
                background-color: #0d9488;
                border-color: #2dd4bf;
                color: #ffffff;
            }
            QPushButton#btn_show:hover {
                background-color: #0f766e;
            }
            QPushButton#btn_view_seg {
                background-color: #d97706;
                border-color: #fbbf24;
                color: #ffffff;
            }
            QPushButton#btn_view_seg:hover {
                background-color: #b45309;
            }
            QSpinBox {
                background-color: #1e293b;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 4px;
                padding: 3px 6px;
                font-size: 12px;
                min-width: 45px;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(8)

        # Title Label
        title = QLabel("Grid Presets:")
        layout.addWidget(title)

        # Presets
        self.btn_2x2 = QPushButton("2 × 2")
        self.btn_2x2.clicked.connect(lambda: self._on_preset_clicked("2x2"))
        layout.addWidget(self.btn_2x2)

        self.btn_3x3 = QPushButton("3 × 3")
        self.btn_3x3.setObjectName("btn_active")
        self.btn_3x3.clicked.connect(lambda: self._on_preset_clicked("3x3"))
        layout.addWidget(self.btn_3x3)

        self.btn_4x4 = QPushButton("4 × 4")
        self.btn_4x4.clicked.connect(lambda: self._on_preset_clicked("4x4"))
        layout.addWidget(self.btn_4x4)

        # Separator 1
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.VLine)
        sep1.setStyleSheet("color: #334155;")
        layout.addWidget(sep1)

        # Custom Dimensions
        lbl_custom = QLabel("Custom:")
        layout.addWidget(lbl_custom)

        self.spin_rows = QSpinBox()
        self.spin_rows.setRange(1, 20)
        self.spin_rows.setValue(3)
        self.spin_rows.setToolTip("Rows")
        layout.addWidget(QLabel("R:"))
        layout.addWidget(self.spin_rows)

        self.spin_cols = QSpinBox()
        self.spin_cols.setRange(1, 20)
        self.spin_cols.setValue(3)
        self.spin_cols.setToolTip("Columns")
        layout.addWidget(QLabel("C:"))
        layout.addWidget(self.spin_cols)

        self.btn_apply_custom = QPushButton("Apply Custom")
        self.btn_apply_custom.clicked.connect(self._on_apply_custom)
        layout.addWidget(self.btn_apply_custom)

        # Separator 2
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.VLine)
        sep2.setStyleSheet("color: #334155;")
        layout.addWidget(sep2)

        # Show, Hide & Clear Buttons
        self.btn_show = QPushButton("Show Grid")
        self.btn_show.setObjectName("btn_show")
        self.btn_show.clicked.connect(self.show_grid_clicked.emit)
        layout.addWidget(self.btn_show)

        self.btn_hide = QPushButton("Hide Grid")
        self.btn_hide.clicked.connect(self.hide_grid_clicked.emit)
        layout.addWidget(self.btn_hide)

        self.btn_clear = QPushButton("Clear Grid")
        self.btn_clear.clicked.connect(self.clear_grid_clicked.emit)
        layout.addWidget(self.btn_clear)

        # Separator 3
        sep3 = QFrame()
        sep3.setFrameShape(QFrame.Shape.VLine)
        sep3.setStyleSheet("color: #334155;")
        layout.addWidget(sep3)

        # View Segment Button
        self.btn_view_segment = QPushButton("View Segment 🔍")
        self.btn_view_segment.setObjectName("btn_view_seg")
        self.btn_view_segment.setToolTip("Enlarge only the selected spatial grid segment (S1-Sn)")
        self.btn_view_segment.clicked.connect(self.view_segment_clicked.emit)
        layout.addWidget(self.btn_view_segment)

        layout.addStretch()

    def _on_preset_clicked(self, preset: str):
        self._highlight_preset(preset)
        self.preset_selected.emit(preset)

    def _on_apply_custom(self):
        self._highlight_preset("custom")
        rows = self.spin_rows.value()
        cols = self.spin_cols.value()
        self.custom_grid_requested.emit(rows, cols)

    def _highlight_preset(self, active_preset: str):
        self.btn_2x2.setObjectName("btn_active" if active_preset == "2x2" else "")
        self.btn_3x3.setObjectName("btn_active" if active_preset == "3x3" else "")
        self.btn_4x4.setObjectName("btn_active" if active_preset == "4x4" else "")
        
        # Re-apply stylesheet state
        self.btn_2x2.setStyle(self.btn_2x2.style())
        self.btn_3x3.setStyle(self.btn_3x3.style())
        self.btn_4x4.setStyle(self.btn_4x4.style())


