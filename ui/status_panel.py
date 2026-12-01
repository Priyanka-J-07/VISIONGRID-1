"""Right-side status and metrics information panel for VisionGrid."""

from typing import Dict, Any, Optional
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame, QGroupBox, QGridLayout, QScrollArea
)


class StatusPanel(QWidget):
    """Information sidebar displaying image properties, active mode, and quality metric summaries."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(300)
        self.setStyleSheet("""
            QWidget {
                background-color: #0f172a;
                color: #f8fafc;
            }
            QScrollArea {
                border: none;
                background-color: #0f172a;
            }
            QGroupBox {
                font-weight: bold;
                font-size: 12px;
                border: 1px solid #334155;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 14px;
                background-color: #1e293b;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
                color: #38bdf8;
            }
            QLabel {
                font-size: 12px;
                color: #cbd5e1;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Scroll container for responsiveness
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        main_layout.addWidget(scroll)

        scroll_content = QWidget()
        scroll.setWidget(scroll_content)

        layout = QVBoxLayout(scroll_content)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        # Header Title
        title_label = QLabel("SYSTEM METRICS")
        title_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #38bdf8; margin-bottom: 2px;")
        layout.addWidget(title_label)

        # State Summary Box (Live Status)
        state_box = QGroupBox("Live Status")
        state_layout = QGridLayout(state_box)
        state_layout.setContentsMargins(10, 10, 10, 10)
        state_layout.setSpacing(8)

        lbl_src_title = QLabel("Source:")
        lbl_src_title.setFont(QFont("Segoe UI", 11))
        state_layout.addWidget(lbl_src_title, 0, 0)
        self.lbl_source = QLabel("None")
        self.lbl_source.setStyleSheet("color: #38bdf8; font-weight: bold; font-size: 12px;")
        state_layout.addWidget(self.lbl_source, 0, 1)

        lbl_res_title = QLabel("Resolution:")
        lbl_res_title.setFont(QFont("Segoe UI", 11))
        state_layout.addWidget(lbl_res_title, 1, 0)
        self.lbl_resolution = QLabel("N/A")
        self.lbl_resolution.setStyleSheet("color: #f8fafc; font-weight: bold; font-size: 12px;")
        state_layout.addWidget(self.lbl_resolution, 1, 1)

        lbl_fps_title = QLabel("FPS:")
        lbl_fps_title.setFont(QFont("Segoe UI", 11))
        state_layout.addWidget(lbl_fps_title, 2, 0)
        self.lbl_fps = QLabel("N/A")
        self.lbl_fps.setStyleSheet("color: #22c55e; font-weight: bold; font-size: 12px;")
        state_layout.addWidget(self.lbl_fps, 2, 1)

        lbl_mode_title = QLabel("Mode:")
        lbl_mode_title.setFont(QFont("Segoe UI", 11))
        state_layout.addWidget(lbl_mode_title, 3, 0)
        self.lbl_mode = QLabel("Full View")
        self.lbl_mode.setStyleSheet("color: #cbd5e1; font-weight: bold; font-size: 12px;")
        state_layout.addWidget(self.lbl_mode, 3, 1)

        lbl_mir_title = QLabel("Camera Mirror:")
        lbl_mir_title.setFont(QFont("Segoe UI", 11))
        state_layout.addWidget(lbl_mir_title, 4, 0)
        self.lbl_mirror = QLabel("OFF (Natural)")
        self.lbl_mirror.setStyleSheet("color: #2dd4bf; font-weight: bold; font-size: 12px;")
        state_layout.addWidget(self.lbl_mirror, 4, 1)

        lbl_seg_title = QLabel("Active Region:")
        lbl_seg_title.setFont(QFont("Segoe UI", 11))
        state_layout.addWidget(lbl_seg_title, 5, 0)
        self.lbl_selected_segment = QLabel("None")
        self.lbl_selected_segment.setStyleSheet("color: #f59e0b; font-weight: bold; font-size: 12px;")
        state_layout.addWidget(self.lbl_selected_segment, 5, 1)

        layout.addWidget(state_box)

        # Global Frame Quality & Uniformity Box (Phase 5)
        self.quality_box = QGroupBox("Global Quality Analysis")
        q_layout = QGridLayout(self.quality_box)
        q_layout.setContentsMargins(10, 10, 10, 10)
        q_layout.setSpacing(8)

        q_layout.addWidget(QLabel("Brightness:"), 0, 0)
        self.lbl_brightness = QLabel("-")
        self.lbl_brightness.setStyleSheet("color: #94a3b8; font-weight: bold;")
        q_layout.addWidget(self.lbl_brightness, 0, 1)

        q_layout.addWidget(QLabel("Contrast:"), 1, 0)
        self.lbl_contrast = QLabel("-")
        self.lbl_contrast.setStyleSheet("color: #94a3b8; font-weight: bold;")
        q_layout.addWidget(self.lbl_contrast, 1, 1)

        q_layout.addWidget(QLabel("Sharpness:"), 2, 0)
        self.lbl_sharpness = QLabel("-")
        self.lbl_sharpness.setStyleSheet("color: #94a3b8; font-weight: bold;")
        q_layout.addWidget(self.lbl_sharpness, 2, 1)

        q_layout.addWidget(QLabel("Noise:"), 3, 0)
        self.lbl_noise = QLabel("-")
        self.lbl_noise.setStyleSheet("color: #94a3b8; font-weight: bold;")
        q_layout.addWidget(self.lbl_noise, 3, 1)

        q_layout.addWidget(QLabel("Exposure:"), 4, 0)
        self.lbl_exposure = QLabel("-")
        self.lbl_exposure.setStyleSheet("color: #94a3b8; font-weight: bold;")
        q_layout.addWidget(self.lbl_exposure, 4, 1)

        q_layout.addWidget(QLabel("Uniformity:"), 5, 0)
        self.lbl_uniformity = QLabel("-")
        self.lbl_uniformity.setStyleSheet("color: #22c55e; font-weight: bold;")
        q_layout.addWidget(self.lbl_uniformity, 5, 1)

        layout.addWidget(self.quality_box)

        # Selected Segment Quality Box (Phase 5)
        self.seg_quality_box = QGroupBox("Selected Region Metrics")
        sq_layout = QGridLayout(self.seg_quality_box)
        sq_layout.setContentsMargins(10, 10, 10, 10)
        sq_layout.setSpacing(8)

        sq_layout.addWidget(QLabel("Region ID:"), 0, 0)
        self.lbl_seg_id = QLabel("None")
        self.lbl_seg_id.setStyleSheet("color: #f59e0b; font-weight: bold;")
        sq_layout.addWidget(self.lbl_seg_id, 0, 1)

        sq_layout.addWidget(QLabel("Brightness:"), 1, 0)
        self.lbl_seg_brightness = QLabel("-")
        self.lbl_seg_brightness.setStyleSheet("color: #94a3b8; font-weight: bold;")
        sq_layout.addWidget(self.lbl_seg_brightness, 1, 1)

        sq_layout.addWidget(QLabel("Contrast:"), 2, 0)
        self.lbl_seg_contrast = QLabel("-")
        self.lbl_seg_contrast.setStyleSheet("color: #94a3b8; font-weight: bold;")
        sq_layout.addWidget(self.lbl_seg_contrast, 2, 1)

        sq_layout.addWidget(QLabel("Sharpness:"), 3, 0)
        self.lbl_seg_sharpness = QLabel("-")
        self.lbl_seg_sharpness.setStyleSheet("color: #94a3b8; font-weight: bold;")
        sq_layout.addWidget(self.lbl_seg_sharpness, 3, 1)

        sq_layout.addWidget(QLabel("Noise:"), 4, 0)
        self.lbl_seg_noise = QLabel("-")
        self.lbl_seg_noise.setStyleSheet("color: #94a3b8; font-weight: bold;")
        sq_layout.addWidget(self.lbl_seg_noise, 4, 1)

        sq_layout.addWidget(QLabel("Exposure:"), 5, 0)
        self.lbl_seg_exposure = QLabel("-")
        self.lbl_seg_exposure.setStyleSheet("color: #94a3b8; font-weight: bold;")
        sq_layout.addWidget(self.lbl_seg_exposure, 5, 1)

        layout.addWidget(self.seg_quality_box)

        # Comparative Metrics Summary Box (Phase 5 Expansion)
        self.comp_quality_box = QGroupBox("Before / After Comparison")
        comp_layout = QGridLayout(self.comp_quality_box)
        comp_layout.setContentsMargins(10, 10, 10, 10)
        comp_layout.setSpacing(8)

        comp_layout.addWidget(QLabel("Metric"), 0, 0)
        lbl_orig_hdr = QLabel("Original")
        lbl_orig_hdr.setStyleSheet("color: #38bdf8; font-weight: bold;")
        comp_layout.addWidget(lbl_orig_hdr, 0, 1)

        lbl_enh_hdr = QLabel("Enhanced")
        lbl_enh_hdr.setStyleSheet("color: #22c55e; font-weight: bold;")
        comp_layout.addWidget(lbl_enh_hdr, 0, 2)

        comp_layout.addWidget(QLabel("Sharpness:"), 1, 0)
        self.lbl_comp_sharp_orig = QLabel("-")
        self.lbl_comp_sharp_orig.setStyleSheet("color: #94a3b8;")
        comp_layout.addWidget(self.lbl_comp_sharp_orig, 1, 1)
        self.lbl_comp_sharp_enh = QLabel("-")
        self.lbl_comp_sharp_enh.setStyleSheet("color: #22c55e; font-weight: bold;")
        comp_layout.addWidget(self.lbl_comp_sharp_enh, 1, 2)

        comp_layout.addWidget(QLabel("Noise Level:"), 2, 0)
        self.lbl_comp_noise_orig = QLabel("-")
        self.lbl_comp_noise_orig.setStyleSheet("color: #94a3b8;")
        comp_layout.addWidget(self.lbl_comp_noise_orig, 2, 1)
        self.lbl_comp_noise_enh = QLabel("-")
        self.lbl_comp_noise_enh.setStyleSheet("color: #22c55e; font-weight: bold;")
        comp_layout.addWidget(self.lbl_comp_noise_enh, 2, 2)

        layout.addWidget(self.comp_quality_box)

        # Object & Motion Results (Phase 7 & 8)
        ai_box = QGroupBox("Detections")
        ai_layout = QGridLayout(ai_box)
        ai_layout.setContentsMargins(10, 10, 10, 10)
        ai_layout.setSpacing(6)

        ai_layout.addWidget(QLabel("Detector State:"), 0, 0)
        self.lbl_det_state = QLabel("OFF")
        self.lbl_det_state.setStyleSheet("color: #94a3b8; font-weight: bold;")
        ai_layout.addWidget(self.lbl_det_state, 0, 1)

        ai_layout.addWidget(QLabel("Objects Found:"), 1, 0)
        self.lbl_objects = QLabel("0")
        self.lbl_objects.setStyleSheet("color: #38bdf8; font-weight: bold;")
        ai_layout.addWidget(self.lbl_objects, 1, 1)

        ai_layout.addWidget(QLabel("Classes:"), 2, 0)
        self.lbl_classes = QLabel("-")
        self.lbl_classes.setStyleSheet("color: #cbd5e1; font-weight: bold;")
        ai_layout.addWidget(self.lbl_classes, 2, 1)

        ai_layout.addWidget(QLabel("Top Confidence:"), 3, 0)
        self.lbl_top_conf = QLabel("-")
        self.lbl_top_conf.setStyleSheet("color: #22c55e; font-weight: bold;")
        ai_layout.addWidget(self.lbl_top_conf, 3, 1)

        ai_layout.addWidget(QLabel("Region Objects:"), 4, 0)
        self.lbl_region_objs = QLabel("-")
        self.lbl_region_objs.setWordWrap(True)
        self.lbl_region_objs.setStyleSheet("color: #f59e0b; font-weight: bold;")
        ai_layout.addWidget(self.lbl_region_objs, 4, 1)

        layout.addWidget(ai_box)


        # Log & Status Bar
        status_box = QGroupBox("Status Messages")
        status_layout = QVBoxLayout(status_box)
        status_layout.setContentsMargins(10, 10, 10, 10)
        self.lbl_status = QLabel("Ready. Select Camera or Upload Image/Video.")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setStyleSheet("color: #f1f5f9; font-size: 12px; line-height: 1.4;")
        status_layout.addWidget(self.lbl_status)
        layout.addWidget(status_box)

        layout.addStretch()

    def update_info(
        self,
        mode: str,
        source: str,
        resolution: str,
        is_mirrored: bool = False,
        selected_segment: str = "None",
        status_msg: str = "",
        fps: str = "N/A"
    ):
        self.lbl_mode.setText(mode)
        self.lbl_source.setText(source)
        self.lbl_resolution.setText(resolution)
        self.lbl_fps.setText(fps)
        self.lbl_mirror.setText("ON (Mirrored)" if is_mirrored else "OFF (Natural)")
        self.lbl_mirror.setStyleSheet("color: #f43f5e; font-weight: bold;" if is_mirrored else "color: #2dd4bf; font-weight: bold;")
        self.lbl_selected_segment.setText(selected_segment)
        if status_msg:
            self.lbl_status.setText(status_msg)

    def update_quality_analysis(
        self,
        global_metrics: Dict[str, Any],
        selected_segment_metrics: Optional[Dict[str, Any]] = None,
        uniformity_metrics: Optional[Dict[str, Any]] = None,
        comparative_metrics: Optional[Dict[str, Any]] = None
    ):
        """Updates numerical quality analysis displays for full frame, selected segment S1-Sn, and Original vs Enhanced."""
        if global_metrics:
            b = global_metrics.get("brightness", {})
            c = global_metrics.get("contrast", {})
            s = global_metrics.get("sharpness", {})
            n = global_metrics.get("noise", {})
            e = global_metrics.get("exposure", {})

            self.lbl_brightness.setText(f"{b.get('mean', 0.0)} ({b.get('status', 'N/A')})")
            self.lbl_contrast.setText(f"{c.get('rms', 0.0)} ({c.get('status', 'N/A')})")
            self.lbl_sharpness.setText(f"{s.get('score', 0.0)} ({s.get('status', 'N/A')})")
            self.lbl_noise.setText(f"{n.get('level', 0.0)} ({n.get('status', 'N/A')})")
            self.lbl_exposure.setText(f"U:{e.get('underexposed_pct', 0.0)}% O:{e.get('overexposed_pct', 0.0)}% ({e.get('status', 'N/A')})")

        if uniformity_metrics:
            u_score = uniformity_metrics.get("score", 0.0)
            u_stat = uniformity_metrics.get("status", "N/A")
            self.lbl_uniformity.setText(f"{u_score}% ({u_stat})")
        else:
            self.lbl_uniformity.setText("N/A")

        if selected_segment_metrics:
            cell_id = selected_segment_metrics.get("cell_id", "None")
            sb = selected_segment_metrics.get("brightness", {})
            sc = selected_segment_metrics.get("contrast", {})
            ss = selected_segment_metrics.get("sharpness", {})
            sn = selected_segment_metrics.get("noise", {})
            se = selected_segment_metrics.get("exposure", {})

            self.lbl_seg_id.setText(cell_id)
            self.lbl_seg_brightness.setText(f"{sb.get('mean', 0.0)} ({sb.get('status', 'N/A')})")
            self.lbl_seg_contrast.setText(f"{sc.get('rms', 0.0)} ({sc.get('status', 'N/A')})")
            self.lbl_seg_sharpness.setText(f"{ss.get('score', 0.0)} ({ss.get('status', 'N/A')})")
            self.lbl_seg_noise.setText(f"{sn.get('level', 0.0)} ({sn.get('status', 'N/A')})")
            self.lbl_seg_exposure.setText(f"U:{se.get('underexposed_pct', 0.0)}% O:{se.get('overexposed_pct', 0.0)}% ({se.get('status', 'N/A')})")
        else:
            self.lbl_seg_id.setText("None")
            self.lbl_seg_brightness.setText("-")
            self.lbl_seg_contrast.setText("-")
            self.lbl_seg_sharpness.setText("-")
            self.lbl_seg_noise.setText("-")
            self.lbl_seg_exposure.setText("-")

        if comparative_metrics:
            orig = comparative_metrics.get("original", {})
            enh = comparative_metrics.get("enhanced", {})

            o_sharp = orig.get("sharpness", {}).get("score", 0.0)
            e_sharp = enh.get("sharpness", {}).get("score", 0.0)
            o_noise = orig.get("noise", {}).get("level", 0.0)
            e_noise = enh.get("noise", {}).get("level", 0.0)

            self.lbl_comp_sharp_orig.setText(str(o_sharp))
            self.lbl_comp_sharp_enh.setText(str(e_sharp))
            self.lbl_comp_noise_orig.setText(str(o_noise))
            self.lbl_comp_noise_enh.setText(str(e_noise))

    def update_detection_info(self, summary: Dict[str, Any]):
        """Updates Object Detection sidebar UI metrics."""
        if not summary or not summary.get("active", False):
            self.lbl_det_state.setText("OFF")
            self.lbl_det_state.setStyleSheet("color: #94a3b8; font-weight: bold;")
            self.lbl_objects.setText("0")
            self.lbl_classes.setText("-")
            self.lbl_top_conf.setText("-")
            self.lbl_region_objs.setText("-")
            return

        self.lbl_det_state.setText("ON")
        self.lbl_det_state.setStyleSheet("color: #0284c7; font-weight: bold;")
        self.lbl_objects.setText(str(summary.get("count", 0)))
        
        classes = summary.get("classes", [])
        self.lbl_classes.setText(", ".join(classes) if classes else "-")

        max_conf = summary.get("max_conf", 0.0)
        self.lbl_top_conf.setText(f"{max_conf}%" if max_conf > 0 else "-")

        reg_objs = summary.get("selected_region_objects", [])
        if reg_objs:
            self.lbl_region_objs.setText(", ".join(reg_objs))
        else:
            self.lbl_region_objs.setText("None in selected region")

    def set_status(self, msg: str):
        self.lbl_status.setText(msg)

