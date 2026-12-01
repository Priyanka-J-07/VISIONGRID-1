"""Quality Heatmap Overlay Engine for VisionGrid (Phase 6 Refined).
Calculates spatial quality variation (Brightness, Contrast, Sharpness, Noise, Exposure, Uniformity)
across grid regions S1-Sn, provides researcher quality classifications (GOOD / MODERATE / POOR),
and renders non-destructive alpha-blended colormap overlays with cell numerical badges.
"""

from typing import Dict, Any, List, Tuple, Optional
import cv2
import numpy as np

from core.constants import (
    HEATMAP_BRIGHTNESS, HEATMAP_CONTRAST, HEATMAP_SHARPNESS,
    HEATMAP_NOISE, HEATMAP_EXPOSURE, HEATMAP_UNIFORMITY,
    COLORMAP_JET, COLORMAP_VIRIDIS, COLORMAP_HOT, COLORMAP_HSV
)
from analysis.quality_metrics import QualityMetrics
from segmentation.grid_manager import GridManager


class HeatmapGenerator:
    """Generates per-segment spatial quality heatmaps, numerical labels, and quality classification badges."""

    @staticmethod
    def get_colormap_id(palette_name: str) -> int:
        """Maps palette name to OpenCV colormap enum."""
        if palette_name == COLORMAP_VIRIDIS:
            return cv2.COLORMAP_VIRIDIS
        elif palette_name == COLORMAP_HOT:
            return cv2.COLORMAP_HOT
        elif palette_name == COLORMAP_HSV:
            return cv2.COLORMAP_HSV
        return cv2.COLORMAP_JET

    @staticmethod
    def classify_metric_quality(metric_name: str, score: float) -> Tuple[str, str, str]:
        """Returns (quality_badge, BGR_color, description) based on objective quality thresholds.
        Badges: GOOD, MODERATE, POOR.
        """
        if metric_name == HEATMAP_SHARPNESS:
            if score >= 80.0:
                return "GOOD", (34, 197, 94), "High Sharpness & Detail"
            elif score >= 35.0:
                return "MODERATE", (234, 179, 8), "Moderate Focus"
            else:
                return "POOR", (239, 68, 68), "Blurry / Low Focus"

        elif metric_name == HEATMAP_NOISE:
            if score < 8.0:
                return "GOOD", (34, 197, 94), "Low Noise / Clean"
            elif score <= 20.0:
                return "MODERATE", (234, 179, 8), "Moderate Noise"
            else:
                return "POOR", (239, 68, 68), "High Noise Artifacts"

        elif metric_name == HEATMAP_BRIGHTNESS:
            if 85.0 <= score <= 170.0:
                return "GOOD", (34, 197, 94), "Balanced Luminance"
            elif 50.0 <= score < 85.0:
                return "MODERATE", (234, 179, 8), "Slightly Dark"
            elif 170.0 < score <= 205.0:
                return "MODERATE", (234, 179, 8), "Slightly Bright"
            elif score < 50.0:
                return "POOR", (239, 68, 68), "Too Dark / Underexposed"
            else:
                return "POOR", (239, 68, 68), "Too Bright / Overexposed"

        elif metric_name == HEATMAP_CONTRAST:
            if 35.0 <= score <= 75.0:
                return "GOOD", (34, 197, 94), "Optimal Contrast Range"
            elif 20.0 <= score < 35.0:
                return "MODERATE", (234, 179, 8), "Low Contrast"
            elif 75.0 < score <= 90.0:
                return "MODERATE", (234, 179, 8), "High Contrast"
            elif score < 20.0:
                return "POOR", (239, 68, 68), "Flat / Low Contrast"
            else:
                return "POOR", (239, 68, 68), "Extreme Harsh Contrast"

        elif metric_name == HEATMAP_EXPOSURE:
            if score < 15.0:
                return "GOOD", (34, 197, 94), "Normal Exposure"
            elif score <= 35.0:
                return "MODERATE", (234, 179, 8), "Mild Exposure Issue"
            else:
                return "POOR", (239, 68, 68), "Severe Under/Overexposure"

        elif metric_name == HEATMAP_UNIFORMITY:
            if score >= 85.0:
                return "GOOD", (34, 197, 94), "High Spatial Uniformity"
            elif score >= 70.0:
                return "MODERATE", (234, 179, 8), "Moderate Variance"
            else:
                return "POOR", (239, 68, 68), "High Spatial Disparity"

        return "GOOD", (34, 197, 94), "Normal"

    @staticmethod
    def calculate_cell_metric(roi: np.ndarray, metric_name: str, gray_roi: Optional[np.ndarray] = None) -> float:
        """Calculates explicit numerical score for a spatial ROI according to metric_name."""
        if roi is None or roi.size == 0:
            return 0.0

        if metric_name == HEATMAP_BRIGHTNESS:
            return QualityMetrics.calculate_brightness(roi, gray=gray_roi)["mean"]
        elif metric_name == HEATMAP_CONTRAST:
            return QualityMetrics.calculate_contrast(roi, gray=gray_roi)["rms"]
        elif metric_name == HEATMAP_SHARPNESS:
            return QualityMetrics.calculate_sharpness(roi, gray=gray_roi)["score"]
        elif metric_name == HEATMAP_NOISE:
            return QualityMetrics.calculate_noise(roi, gray=gray_roi)["level"]
        elif metric_name == HEATMAP_EXPOSURE:
            exp = QualityMetrics.calculate_exposure(roi, gray=gray_roi)
            return exp["underexposed_pct"] + exp["overexposed_pct"]
        elif metric_name == HEATMAP_UNIFORMITY:
            b = QualityMetrics.calculate_brightness(roi, gray=gray_roi)
            return max(0.0, 100.0 - b["std"])
        return QualityMetrics.calculate_brightness(roi, gray=gray_roi)["mean"]

    @staticmethod
    def generate_heatmap_overlay(
        frame: np.ndarray,
        grid_manager: GridManager,
        metric_name: str = HEATMAP_SHARPNESS,
        palette_name: str = COLORMAP_JET,
        opacity: float = 0.45,
        render_cell_labels: bool = True
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Generates alpha-blended spatial heatmap overlay over grid cells S1-Sn.
        Renders compact numerical scores and GOOD / MODERATE / POOR classification badges on each cell.
        Returns (blended_frame, heatmap_stats) without modifying original frame data.
        """
        if frame is None or frame.size == 0 or grid_manager is None:
            return frame, {}

        h, w = frame.shape[:2]
        cells = grid_manager.calculate_cells(w, h)
        if not cells:
            return frame.copy(), {}

        gray_frame = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if frame.ndim == 3 else frame

        # 1. Calculate raw metric score for each cell
        cell_data = []
        for cell in cells:
            roi = frame[cell.y_min:cell.y_max, cell.x_min:cell.x_max]
            gray_roi = gray_frame[cell.y_min:cell.y_max, cell.x_min:cell.x_max]
            score = HeatmapGenerator.calculate_cell_metric(roi, metric_name, gray_roi=gray_roi)
            badge, bgr_color, desc = HeatmapGenerator.classify_metric_quality(metric_name, score)
            cell_data.append({
                "cell": cell,
                "score": score,
                "badge": badge,
                "bgr_color": bgr_color,
                "desc": desc
            })

        scores_arr = np.array([item["score"] for item in cell_data])
        min_score = float(np.min(scores_arr)) if len(scores_arr) > 0 else 0.0
        max_score = float(np.max(scores_arr)) if len(scores_arr) > 0 else 1.0

        # 2. Normalize scores to [0, 255]
        range_diff = (max_score - min_score) if max_score > min_score else 1.0

        # Create blank colormap canvas
        heatmap_canvas = np.zeros((h, w, 3), dtype=np.uint8)

        # Build colormap lookup table
        cmap_id = HeatmapGenerator.get_colormap_id(palette_name)
        lut_in = np.arange(0, 256, dtype=np.uint8).reshape((1, 256, 1))
        lut_out = cv2.applyColorMap(lut_in, cmap_id)
        lut_rgb = cv2.cvtColor(lut_out, cv2.COLOR_BGR2RGB)[0]

        # Fill each cell rectangle with its normalized colormap color
        for item in cell_data:
            cell = item["cell"]
            score = item["score"]
            norm_val = int(round(((score - min_score) / range_diff) * 255.0))
            norm_val = max(0, min(255, norm_val))
            cell_color = lut_rgb[norm_val].tolist()

            heatmap_canvas[cell.y_min:cell.y_max, cell.x_min:cell.x_max] = cell_color

        # 3. Alpha blend heatmap canvas with frame
        alpha = max(0.0, min(1.0, opacity))
        blended = cv2.addWeighted(frame, 1.0 - alpha, heatmap_canvas, alpha, 0)

        # 4. Render numerical values and classification badges directly on grid cells
        if render_cell_labels:
            for item in cell_data:
                cell = item["cell"]
                score = item["score"]
                badge = item["badge"]

                cell_w = cell.x_max - cell.x_min
                cell_h = cell.y_max - cell.y_min

                # Only draw labels if cell is sufficiently large
                if cell_w > 40 and cell_h > 35:
                    font = cv2.FONT_HERSHEY_SIMPLEX
                    scale = max(0.35, min(0.65, min(cell_w, cell_h) / 220.0))
                    thickness = 1

                    line1 = f"{cell.cell_id}"
                    line2 = f"{score:.1f}"
                    line3 = f"[{badge}]"

                    # Center point of cell
                    cx = cell.x_min + cell_w // 2
                    cy = cell.y_min + cell_h // 2

                    # Calculate text heights to stack vertically
                    t_size1 = cv2.getTextSize(line1, font, scale, thickness)[0]
                    t_size2 = cv2.getTextSize(line2, font, scale, thickness)[0]
                    t_size3 = cv2.getTextSize(line3, font, scale, thickness)[0]

                    total_h = t_size1[1] + t_size2[1] + t_size3[1] + 12
                    start_y = cy - total_h // 2 + t_size1[1]

                    # Helper to draw outlined text for maximum contrast
                    def draw_outlined_text(img, text, x, y, font, scale, color, thick):
                        cv2.putText(img, text, (x, y), font, scale, (0, 0, 0), thick + 2, cv2.LINE_AA)
                        cv2.putText(img, text, (x, y), font, scale, color, thick, cv2.LINE_AA)

                    # Draw Line 1 (Cell ID)
                    x1 = cx - t_size1[0] // 2
                    draw_outlined_text(blended, line1, x1, start_y, font, scale, (255, 255, 255), thickness)

                    # Draw Line 2 (Score)
                    y2 = start_y + t_size2[1] + 4
                    x2 = cx - t_size2[0] // 2
                    draw_outlined_text(blended, line2, x2, y2, font, scale, (248, 250, 252), thickness)

                    # Draw Line 3 (Badge)
                    badge_bgr = item["bgr_color"]
                    badge_rgb = (badge_bgr[2], badge_bgr[1], badge_bgr[0])
                    y3 = y2 + t_size3[1] + 4
                    x3 = cx - t_size3[0] // 2
                    draw_outlined_text(blended, line3, x3, y3, font, scale * 0.9, badge_rgb, thickness + 1)

        stats = {
            "metric": metric_name,
            "palette": palette_name,
            "min_score": round(min_score, 2),
            "max_score": round(max_score, 2),
            "cell_count": len(cells),
            "cell_data": cell_data
        }

        return blended, stats
