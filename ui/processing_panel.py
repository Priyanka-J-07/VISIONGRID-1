"""Image Processing & Enhancement sub-toolbar widget for VisionGrid.
Provides Research Enhancement Presets (Low-Quality Webcam, Low-Light, Detail, Noise Reduction),
filter selection, interactive intensity controls, Before/After View toggle, and Preview/Apply/Reset actions.
"""

from typing import Dict, Any
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout, QComboBox, QSlider, QLabel, QPushButton, QFrame

from core.constants import (
    FILTER_NONE, FILTER_BRIGHTNESS, FILTER_CONTRAST, FILTER_GRAYSCALE,
    FILTER_BLUR, FILTER_SHARPEN, FILTER_EDGE, FILTER_CLAHE,
    FILTER_DENOISE, FILTER_GAMMA, FILTER_AUTO_EXPOSURE, FILTER_WHITE_BALANCE, FILTER_UPSCALE,
    PRESET_ORIGINAL, PRESET_WEBCAM, PRESET_LOW_LIGHT, PRESET_DETAIL,
    PRESET_NOISE_REDUCTION, PRESET_HIGH_CONTRAST, PRESET_CUSTOM,
    VIEW_ENHANCED, VIEW_ORIGINAL
)


class ProcessingPanel(QWidget):
    """Sub-toolbar for non-destructive Phase 4 & Phase 5 image/video enhancement configuration."""

    filter_preview_requested = Signal(str, dict)  # Emits (filter_type, params_dict)
    filter_apply_requested = Signal(str, dict)    # Emits (filter_type, params_dict)
    preset_applied = Signal(str, dict)            # Emits (preset_name, params_dict)
    reset_processing_requested = Signal()        # Emits signal to clear active processing
    view_mode_toggled = Signal(str)               # Emits VIEW_ENHANCED or VIEW_ORIGINAL

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_filter = FILTER_NONE
        self.current_preset = PRESET_ORIGINAL
        self.current_view_mode = VIEW_ENHANCED

        self.setStyleSheet("""
            QWidget {
                background-color: #0f172a;
                border-top: 1px solid #1e293b;
            }
            QComboBox {
                background-color: #1e293b;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 4px;
                padding: 4px 8px;
                font-weight: 600;
                font-size: 11px;
                min-width: 130px;
            }
            QComboBox QAbstractItemView {
                background-color: #1e293b;
                color: #f8fafc;
                selection-background-color: #0284c7;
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
            QPushButton#btn_view_toggle {
                background-color: #0284c7;
                border-color: #38bdf8;
                color: #ffffff;
                font-weight: bold;
            }
            QPushButton#btn_apply {
                background-color: #0d9488;
                border-color: #2dd4bf;
                color: #ffffff;
            }
            QPushButton#btn_apply:hover {
                background-color: #0f766e;
            }
            QPushButton#btn_reset {
                background-color: #991b1b;
                border-color: #ef4444;
                color: #ffffff;
            }
            QPushButton#btn_reset:hover {
                background-color: #b91c1c;
            }
            QSlider::groove:horizontal {
                border: 1px solid #334155;
                height: 6px;
                background: #1e293b;
                border-radius: 3px;
            }
            QSlider::sub-page:horizontal {
                background: #38bdf8;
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
        layout.setSpacing(8)

        # Preset Selector
        lbl_preset = QLabel("Preset:")
        self.combo_preset = QComboBox()
        self.combo_preset.addItems([
            PRESET_ORIGINAL,
            PRESET_WEBCAM,
            PRESET_LOW_LIGHT,
            PRESET_DETAIL,
            PRESET_NOISE_REDUCTION,
            PRESET_HIGH_CONTRAST,
            PRESET_CUSTOM
        ])
        self.combo_preset.currentTextChanged.connect(self._on_preset_changed)

        # Separator 1
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.VLine)
        sep1.setStyleSheet("color: #334155;")

        # Custom Filter Selector
        lbl_filter = QLabel("Filter:")
        self.combo_filter = QComboBox()
        self.combo_filter.addItems([
            FILTER_NONE,
            FILTER_DENOISE,
            FILTER_SHARPEN,
            FILTER_BRIGHTNESS,
            FILTER_CONTRAST,
            FILTER_CLAHE,
            FILTER_GAMMA,
            FILTER_AUTO_EXPOSURE,
            FILTER_WHITE_BALANCE,
            FILTER_UPSCALE,
            FILTER_GRAYSCALE,
            FILTER_BLUR,
            FILTER_EDGE
        ])
        self.combo_filter.currentTextChanged.connect(self._on_filter_changed)

        # Intensity Label & Slider
        self.lbl_param = QLabel("Intensity:")
        self.lbl_param_val = QLabel("0")
        self.slider_param = QSlider(Qt.Orientation.Horizontal)
        self.slider_param.valueChanged.connect(self._on_slider_changed)

        # Separator 2
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.VLine)
        sep2.setStyleSheet("color: #334155;")

        # View Toggle Button (Original vs Enhanced)
        self.btn_view_toggle = QPushButton("View: ENHANCED")
        self.btn_view_toggle.setObjectName("btn_view_toggle")
        self.btn_view_toggle.setToolTip("Toggle canvas view between ENHANCED and untouched ORIGINAL frame")
        self.btn_view_toggle.clicked.connect(self._on_toggle_view_mode)

        # Action Buttons
        self.btn_preview = QPushButton("Preview")
        self.btn_preview.clicked.connect(self._on_preview_clicked)

        self.btn_apply = QPushButton("Apply Filter")
        self.btn_apply.setObjectName("btn_apply")
        self.btn_apply.clicked.connect(self._on_apply_clicked)

        self.btn_reset = QPushButton("Reset Processing")
        self.btn_reset.setObjectName("btn_reset")
        self.btn_reset.clicked.connect(self._on_reset_clicked)

        layout.addWidget(lbl_preset)
        layout.addWidget(self.combo_preset)
        layout.addWidget(sep1)
        layout.addWidget(lbl_filter)
        layout.addWidget(self.combo_filter)
        layout.addWidget(self.lbl_param)
        layout.addWidget(self.slider_param, stretch=1)
        layout.addWidget(self.lbl_param_val)
        layout.addWidget(sep2)
        layout.addWidget(self.btn_view_toggle)
        layout.addWidget(self.btn_preview)
        layout.addWidget(self.btn_apply)
        layout.addWidget(self.btn_reset)

        self._update_slider_bounds(FILTER_NONE)

    def _on_preset_changed(self, preset_name: str):
        self.current_preset = preset_name
        if preset_name != PRESET_ORIGINAL:
            self.preset_applied.emit(preset_name, self.get_current_params())

    def _on_toggle_view_mode(self):
        if self.current_view_mode == VIEW_ENHANCED:
            self.current_view_mode = VIEW_ORIGINAL
            self.btn_view_toggle.setText("View: ORIGINAL")
            self.btn_view_toggle.setStyleSheet("background-color: #f59e0b; border-color: #fbbf24; color: #0f172a; font-weight: bold;")
        else:
            self.current_view_mode = VIEW_ENHANCED
            self.btn_view_toggle.setText("View: ENHANCED")
            self.btn_view_toggle.setStyleSheet("background-color: #0284c7; border-color: #38bdf8; color: #ffffff; font-weight: bold;")
        self.view_mode_toggled.emit(self.current_view_mode)

    def _on_filter_changed(self, filter_name: str):
        self.current_filter = filter_name
        self._update_slider_bounds(filter_name)
        if filter_name != FILTER_NONE:
            self.combo_preset.blockSignals(True)
            self.combo_preset.setCurrentText(PRESET_CUSTOM)
            self.combo_preset.blockSignals(False)
            self._emit_preview()

    def _update_slider_bounds(self, filter_name: str):
        """Sets slider range and defaults according to selected filter."""
        self.slider_param.blockSignals(True)
        if filter_name == FILTER_DENOISE:
            self.lbl_param.setText("Strength:")
            self.slider_param.setRange(5, 75)
            self.slider_param.setValue(25)
            self.lbl_param_val.setText("25")
            self.slider_param.setEnabled(True)
        elif filter_name == FILTER_GAMMA:
            self.lbl_param.setText("Gamma:")
            self.slider_param.setRange(5, 25)
            self.slider_param.setValue(12)
            self.lbl_param_val.setText("1.2")
            self.slider_param.setEnabled(True)
        elif filter_name == FILTER_BRIGHTNESS:
            self.lbl_param.setText("Offset:")
            self.slider_param.setRange(-100, 100)
            self.slider_param.setValue(30)
            self.lbl_param_val.setText("+30")
            self.slider_param.setEnabled(True)
        elif filter_name == FILTER_CONTRAST:
            self.lbl_param.setText("Factor (%):")
            self.slider_param.setRange(20, 300)
            self.slider_param.setValue(150)
            self.lbl_param_val.setText("150%")
            self.slider_param.setEnabled(True)
        elif filter_name == FILTER_BLUR:
            self.lbl_param.setText("Kernel Size:")
            self.slider_param.setRange(3, 31)
            self.slider_param.setSingleStep(2)
            self.slider_param.setValue(9)
            self.lbl_param_val.setText("9px")
            self.slider_param.setEnabled(True)
        elif filter_name == FILTER_SHARPEN:
            self.lbl_param.setText("Amount:")
            self.slider_param.setRange(1, 50)
            self.slider_param.setValue(10)
            self.lbl_param_val.setText("1.0")
            self.slider_param.setEnabled(True)
        elif filter_name == FILTER_EDGE:
            self.lbl_param.setText("Threshold:")
            self.slider_param.setRange(20, 300)
            self.slider_param.setValue(100)
            self.lbl_param_val.setText("100")
            self.slider_param.setEnabled(True)
        elif filter_name == FILTER_CLAHE:
            self.lbl_param.setText("Clip Limit:")
            self.slider_param.setRange(10, 80)
            self.slider_param.setValue(30)
            self.lbl_param_val.setText("3.0")
            self.slider_param.setEnabled(True)
        elif filter_name == FILTER_UPSCALE:
            self.lbl_param.setText("Scale Factor:")
            self.slider_param.setRange(11, 25)
            self.slider_param.setValue(15)
            self.lbl_param_val.setText("1.5x")
            self.slider_param.setEnabled(True)
        else:  # None, Grayscale, Auto Exposure, White Balance
            self.lbl_param.setText("Intensity:")
            self.slider_param.setRange(0, 100)
            self.slider_param.setValue(0)
            self.lbl_param_val.setText("N/A")
            self.slider_param.setEnabled(False)
        self.slider_param.blockSignals(False)

    def _on_slider_changed(self, value: int):
        if self.current_filter == FILTER_DENOISE:
            self.lbl_param_val.setText(str(value))
        elif self.current_filter == FILTER_GAMMA:
            self.lbl_param_val.setText(f"{value / 10.0:.1f}")
        elif self.current_filter == FILTER_BRIGHTNESS:
            self.lbl_param_val.setText(f"{value:+d}")
        elif self.current_filter == FILTER_CONTRAST:
            self.lbl_param_val.setText(f"{value}%")
        elif self.current_filter == FILTER_BLUR:
            val = value if value % 2 == 1 else value + 1
            self.lbl_param_val.setText(f"{val}px")
        elif self.current_filter == FILTER_SHARPEN:
            self.lbl_param_val.setText(f"{value / 10.0:.1f}")
        elif self.current_filter == FILTER_EDGE:
            self.lbl_param_val.setText(str(value))
        elif self.current_filter == FILTER_CLAHE:
            self.lbl_param_val.setText(f"{value / 10.0:.1f}")
        elif self.current_filter == FILTER_UPSCALE:
            self.lbl_param_val.setText(f"{value / 10.0:.1f}x")
            
        self._emit_preview()

    def get_current_params(self) -> Dict[str, Any]:
        """Builds parameter dict for current filter settings."""
        val = self.slider_param.value()
        if self.current_filter == FILTER_DENOISE:
            return {"strength": val}
        elif self.current_filter == FILTER_GAMMA:
            return {"gamma": val / 10.0}
        elif self.current_filter == FILTER_BRIGHTNESS:
            return {"brightness": val}
        elif self.current_filter == FILTER_CONTRAST:
            return {"contrast": val / 100.0}
        elif self.current_filter == FILTER_BLUR:
            k = val if val % 2 == 1 else val + 1
            return {"kernel_size": k}
        elif self.current_filter == FILTER_SHARPEN:
            return {"amount": val / 10.0}
        elif self.current_filter == FILTER_EDGE:
            return {"threshold1": val, "threshold2": val * 2}
        elif self.current_filter == FILTER_CLAHE:
            return {"clip_limit": val / 10.0, "tile_size": 8}
        elif self.current_filter == FILTER_UPSCALE:
            return {"scale": val / 10.0}
        return {}

    def _emit_preview(self):
        if self.current_filter != FILTER_NONE:
            self.filter_preview_requested.emit(self.current_filter, self.get_current_params())

    def _on_preview_clicked(self):
        self._emit_preview()

    def _on_apply_clicked(self):
        if self.current_filter != FILTER_NONE:
            self.filter_apply_requested.emit(self.current_filter, self.get_current_params())

    def _on_reset_clicked(self):
        self.combo_preset.blockSignals(True)
        self.combo_preset.setCurrentText(PRESET_ORIGINAL)
        self.combo_preset.blockSignals(False)
        self.combo_filter.blockSignals(True)
        self.combo_filter.setCurrentText(FILTER_NONE)
        self.combo_filter.blockSignals(False)
        self._update_slider_bounds(FILTER_NONE)
        self.reset_processing_requested.emit()
