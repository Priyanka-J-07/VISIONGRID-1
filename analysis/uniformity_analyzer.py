"""High-level Uniformity & Comparative Image Quality Analyzer for VisionGrid.
Computes full-frame metrics and per-segment S1-Sn spatial region quality metrics.
Supports BEFORE / AFTER (Original vs Enhanced) comparative analysis.
"""

from typing import Dict, Any, Optional, List, Tuple
import numpy as np
import cv2
from analysis.quality_metrics import QualityMetrics
from segmentation.grid_manager import GridManager


class UniformityAnalyzer:
    """Orchestrates comparative image quality analysis for whole frames and spatial grid segments S1-Sn."""

    @staticmethod
    def analyze_full_frame(frame: np.ndarray) -> Dict[str, Any]:
        """Calculates global metrics for the input frame without modifying it."""
        if frame is None or frame.size == 0:
            return {}

        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if frame.ndim == 3 else frame

        return {
            "brightness": QualityMetrics.calculate_brightness(frame, gray=gray),
            "contrast": QualityMetrics.calculate_contrast(frame, gray=gray),
            "sharpness": QualityMetrics.calculate_sharpness(frame, gray=gray),
            "noise": QualityMetrics.calculate_noise(frame, gray=gray),
            "exposure": QualityMetrics.calculate_exposure(frame, gray=gray)
        }

    @staticmethod
    def analyze_comparative(
        original_frame: np.ndarray,
        enhanced_frame: np.ndarray
    ) -> Dict[str, Any]:
        """Calculates side-by-side numerical metrics comparing Original vs Enhanced frame state."""
        orig_metrics = UniformityAnalyzer.analyze_full_frame(original_frame) if original_frame is not None else {}
        enh_metrics = UniformityAnalyzer.analyze_full_frame(enhanced_frame) if enhanced_frame is not None else {}
        return {
            "original": orig_metrics,
            "enhanced": enh_metrics
        }

    @staticmethod
    def analyze_grid_segments(
        frame: np.ndarray,
        grid_manager: GridManager,
        selected_cell_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Calculates per-segment metrics for S1-Sn spatial regions and grid uniformity."""
        if frame is None or frame.size == 0 or grid_manager is None:
            return {"per_segment": {}, "selected_segment": None, "uniformity": {}}

        h, w = frame.shape[:2]
        cells = grid_manager.calculate_cells(w, h)
        
        per_segment = {}
        segment_brightnesses = []
        selected_metrics = None

        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if frame.ndim == 3 else frame

        for cell in cells:
            roi = frame[cell.y_min:cell.y_max, cell.x_min:cell.x_max]
            gray_roi = gray[cell.y_min:cell.y_max, cell.x_min:cell.x_max]
            if roi.size == 0 or gray_roi.size == 0:
                continue

            cell_metrics = {
                "cell_id": cell.cell_id,
                "row": cell.row,
                "col": cell.col,
                "brightness": QualityMetrics.calculate_brightness(roi, gray=gray_roi),
                "contrast": QualityMetrics.calculate_contrast(roi, gray=gray_roi),
                "sharpness": QualityMetrics.calculate_sharpness(roi, gray=gray_roi),
                "noise": QualityMetrics.calculate_noise(roi, gray=gray_roi),
                "exposure": QualityMetrics.calculate_exposure(roi, gray=gray_roi)
            }
            per_segment[cell.cell_id] = cell_metrics
            segment_brightnesses.append(cell_metrics["brightness"]["mean"])

            if selected_cell_id and cell.cell_id == selected_cell_id:
                selected_metrics = cell_metrics

        uniformity = QualityMetrics.calculate_uniformity(segment_brightnesses)

        return {
            "per_segment": per_segment,
            "selected_segment": selected_metrics,
            "uniformity": uniformity
        }
