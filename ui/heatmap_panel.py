"""Quality Heatmaps sub-toolbar widget with Dynamic Researcher Legend for VisionGrid (Phase 6 Refined).
Provides Heatmap ON/OFF toggle, metric selector, palette selector, opacity slider, Clear action,
and dynamic legend explaining metric semantics (GOOD / MODERATE / POOR).
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QComboBox, QSlider, QLabel, QPushButton, QFrame
)

from core.constants import (
    HEATMAP_BRIGHTNESS, HEATMAP_CONTRAST, HEATMAP_SHARPNESS,
    HEATMAP_NOISE, HEATMAP_EXPOSURE, HEATMAP_UNIFORMITY,
    COLORMAP_JET, COLORMAP_VIRIDIS, COLORMAP_HOT, COLORMAP_HSV
)


class HeatmapPanel(QWidget):
    """Sub-toolbar and dynamic legend for non-destructive Phase 6 quality heatmaps."""

    heatmap_toggled = Signal(bool)     # Emits is_active
    metric_changed = Signal(str)      # Emits metric_name
    palette_changed = Signal(str)     # Emits palette_name
    opacity_changed = Signal(float)   # Emits opacity (0.1 to 1.0)
    clear_requested = Signal()        # Emits signal to disable and clear heatmap

    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_active: bool = False
        self.current_metric: str = HEATMAP_SHARPNESS
        self.current_palette: str = COLORMAP_JET
        self.current_opacity: float = 0.45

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
                min-width: 120px;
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
                background: #eab308;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #f8fafc;
                border: 2px solid #eab308;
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

        main_v_layout = QVBoxLayout(self)
        main_v_layout.setContentsMargins(12, 6, 12, 6)
        main_v_layout.setSpacing(6)

        # Row 1: Controls (Toggle, Metric, Palette, Opacity, Clear)
        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(8)

        self.btn_toggle = QPushButton("● Heatmap: OFF")
        self.btn_toggle.setObjectName("btn_toggle")
        self.btn_toggle.setToolTip("Toggle visual quality heatmap overlay ON/OFF")
        self.btn_toggle.clicked.connect(self._on_toggle_clicked)

        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.VLine)
        sep1.setStyleSheet("color: #334155;")

        lbl_metric = QLabel("Metric:")
        self.combo_metric = QComboBox()
        self.combo_metric.addItems([
            HEATMAP_SHARPNESS,
            HEATMAP_BRIGHTNESS,
            HEATMAP_CONTRAST,
            HEATMAP_NOISE,
            HEATMAP_EXPOSURE,
            HEATMAP_UNIFORMITY
        ])
        self.combo_metric.currentTextChanged.connect(self._on_metric_changed)

        lbl_palette = QLabel("Palette:")
        self.combo_palette = QComboBox()
        self.combo_palette.addItems([
            COLORMAP_JET,
            COLORMAP_VIRIDIS,
            COLORMAP_HOT,
            COLORMAP_HSV
        ])
        self.combo_palette.currentTextChanged.connect(self._on_palette_changed)

        lbl_opacity = QLabel("Opacity:")
        self.lbl_opacity_val = QLabel("45%")
        self.slider_opacity = QSlider(Qt.Orientation.Horizontal)
        self.slider_opacity.setRange(10, 100)
        self.slider_opacity.setValue(45)
        self.slider_opacity.valueChanged.connect(self._on_opacity_changed)

        self.btn_clear = QPushButton("Clear Heatmap")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.clicked.connect(self._on_clear_clicked)

        controls_layout.addWidget(self.btn_toggle)
        controls_layout.addWidget(sep1)
        controls_layout.addWidget(lbl_metric)
        controls_layout.addWidget(self.combo_metric)
        controls_layout.addWidget(lbl_palette)
        controls_layout.addWidget(self.combo_palette)
        controls_layout.addWidget(lbl_opacity)
        controls_layout.addWidget(self.slider_opacity, stretch=1)
        controls_layout.addWidget(self.lbl_opacity_val)
        controls_layout.addWidget(self.btn_clear)

        # Row 2: Dynamic Researcher Legend
        self.legend_frame = QFrame()
        self.legend_frame.setStyleSheet("""
            QFrame {
                background-color: #1e293b;
                border: 1px solid #334155;
                border-radius: 4px;
                padding: 4px 8px;
            }
        """)
        legend_layout = QHBoxLayout(self.legend_frame)
        legend_layout.setContentsMargins(8, 2, 8, 2)
        legend_layout.setSpacing(12)

        self.lbl_legend_title = QLabel("LEGEND (SHARPNESS):")
        self.lbl_legend_title.setStyleSheet("color: #38bdf8; font-weight: bold; font-size: 11px;")

        # Badges
        self.badge_poor = QLabel("POOR (<35)")
        self.badge_poor.setStyleSheet("background-color: #7f1d1d; color: #fca5a5; border: 1px solid #ef4444; border-radius: 3px; padding: 2px 6px; font-weight: bold; font-size: 10px;")

        self.lbl_arrow1 = QLabel("➔")
        self.lbl_arrow1.setStyleSheet("color: #64748b;")

        self.badge_mod = QLabel("MODERATE (35-80)")
        self.badge_mod.setStyleSheet("background-color: #713f12; color: #fde047; border: 1px solid #eab308; border-radius: 3px; padding: 2px 6px; font-weight: bold; font-size: 10px;")

        self.lbl_arrow2 = QLabel("➔")
        self.lbl_arrow2.setStyleSheet("color: #64748b;")

        self.badge_good = QLabel("GOOD (>80)")
        self.badge_good.setStyleSheet("background-color: #14532d; color: #86efac; border: 1px solid #22c55e; border-radius: 3px; padding: 2px 6px; font-weight: bold; font-size: 10px;")

        self.lbl_legend_desc = QLabel("Higher values = Crisp focus & fine detail.")
        self.lbl_legend_desc.setStyleSheet("color: #94a3b8; font-style: italic; font-size: 10px;")

        legend_layout.addWidget(self.lbl_legend_title)
        legend_layout.addWidget(self.badge_poor)
        legend_layout.addWidget(self.lbl_arrow1)
        legend_layout.addWidget(self.badge_mod)
        legend_layout.addWidget(self.lbl_arrow2)
        legend_layout.addWidget(self.badge_good)
        legend_layout.addWidget(self.lbl_legend_desc, stretch=1)

        main_v_layout.addLayout(controls_layout)
        main_v_layout.addWidget(self.legend_frame)

        self._update_legend(self.current_metric)

    def _on_toggle_clicked(self):
        self.is_active = not self.is_active
        self._update_toggle_style()
        self.heatmap_toggled.emit(self.is_active)

    def set_active_state(self, active: bool):
        self.is_active = active
        self._update_toggle_style()

    def _update_toggle_style(self):
        if self.is_active:
            self.btn_toggle.setText("● Heatmap: ON")
            self.btn_toggle.setStyleSheet("background-color: #eab308; border-color: #facc15; color: #0f172a; font-weight: bold;")
        else:
            self.btn_toggle.setText("● Heatmap: OFF")
            self.btn_toggle.setStyleSheet("background-color: #1e293b; border-color: #334155; color: #cbd5e1; font-weight: bold;")

    def _on_metric_changed(self, metric_name: str):
        self.current_metric = metric_name
        self._update_legend(metric_name)
        self.metric_changed.emit(metric_name)

    def _on_palette_changed(self, palette_name: str):
        self.current_palette = palette_name
        self.palette_changed.emit(palette_name)

    def _on_opacity_changed(self, value: int):
        self.current_opacity = value / 100.0
        self.lbl_opacity_val.setText(f"{value}%")
        self.opacity_changed.emit(self.current_opacity)

    def _on_clear_clicked(self):
        self.is_active = False
        self._update_toggle_style()
        self.clear_requested.emit()

    def _update_legend(self, metric_name: str):
        """Dynamically updates the researcher legend labels and guidance note based on metric semantics."""
        self.lbl_legend_title.setText(f"LEGEND ({metric_name.upper()}):")

        if metric_name == HEATMAP_SHARPNESS:
            self.badge_poor.setText("POOR (<35)")
            self.badge_mod.setText("MODERATE (35-80)")
            self.badge_good.setText("GOOD (>80)")
            self.lbl_legend_desc.setText("Higher score = Sharp focus & high edge detail (Desirable).")

        elif metric_name == HEATMAP_NOISE:
            self.badge_good.setText("GOOD (<8)")
            self.badge_mod.setText("MODERATE (8-20)")
            self.badge_poor.setText("POOR (>20)")
            self.lbl_legend_desc.setText("Lower score = Clean frame. Higher score = High sensor grain/noise (Problem).")

        elif metric_name == HEATMAP_BRIGHTNESS:
            self.badge_poor.setText("TOO DARK (<50)")
            self.badge_mod.setText("MODERATE (50-85)")
            self.badge_good.setText("BALANCED (85-170)")
            self.lbl_legend_desc.setText("Balanced mean luminance (85–170) is ideal. Extreme low/high indicate bad lighting.")

        elif metric_name == HEATMAP_CONTRAST:
            self.badge_poor.setText("FLAT / LOW (<20)")
            self.badge_mod.setText("MODERATE (20-35)")
            self.badge_good.setText("OPTIMAL (35-75)")
            self.lbl_legend_desc.setText("Optimal RMS contrast (35–75). Extreme contrast (>90) causes harsh shadow clipping.")

        elif metric_name == HEATMAP_EXPOSURE:
            self.badge_good.setText("BALANCED (<15%)")
            self.badge_mod.setText("MILD ISSUE (15-35%)")
            self.badge_poor.setText("SEVERE (>35%)")
            self.lbl_legend_desc.setText("Percentage of clipped pixels. Lower percentage = Proper camera exposure.")

        elif metric_name == HEATMAP_UNIFORMITY:
            self.badge_poor.setText("POOR (<70%)")
            self.badge_mod.setText("MODERATE (70-85%)")
            self.badge_good.setText("HIGH (>85%)")
            self.lbl_legend_desc.setText("Consistency across S1-Sn grid cells. Higher % = Even spatial illumination.")
