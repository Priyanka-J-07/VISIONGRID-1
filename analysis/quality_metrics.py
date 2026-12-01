"""Reproducible Image Quality & Uniformity Metrics Engine for VisionGrid.
Provides mathematical calculations for Brightness, Contrast, Sharpness, Noise, Exposure, and Uniformity.
All operations operate non-destructively on RGB uint8 frame arrays.
"""

from typing import Dict, Any, List
import cv2
import numpy as np


class QualityMetrics:
    """Mathematical calculations for image quality and spatial uniformity metrics."""

    @staticmethod
    def calculate_brightness(frame: np.ndarray, gray: np.ndarray = None) -> Dict[str, Any]:
        """Calculates mean grayscale brightness and standard deviation (0.0 to 255.0)."""
        if frame is None or frame.size == 0:
            return {"mean": 0.0, "std": 0.0, "status": "N/A"}

        if gray is None:
            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if frame.ndim == 3 else frame
        mean_val = float(np.mean(gray))
        std_val = float(np.std(gray))

        if mean_val < 60.0:
            status = "Dark"
        elif mean_val > 190.0:
            status = "Bright"
        else:
            status = "Normal"

        return {
            "mean": round(mean_val, 2),
            "std": round(std_val, 2),
            "status": status
        }

    @staticmethod
    def calculate_contrast(frame: np.ndarray, gray: np.ndarray = None) -> Dict[str, Any]:
        """Calculates RMS contrast (luminance standard deviation) and dynamic range."""
        if frame is None or frame.size == 0:
            return {"rms": 0.0, "min": 0, "max": 0, "status": "N/A"}

        if gray is None:
            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if frame.ndim == 3 else frame
        rms_val = float(np.std(gray))
        min_val = int(np.min(gray))
        max_val = int(np.max(gray))

        if rms_val < 25.0:
            status = "Low"
        elif rms_val > 65.0:
            status = "High"
        else:
            status = "Good"

        return {
            "rms": round(rms_val, 2),
            "min": min_val,
            "max": max_val,
            "status": status
        }

    @staticmethod
    def calculate_sharpness(frame: np.ndarray, gray: np.ndarray = None) -> Dict[str, Any]:
        """Calculates sharpness via Variance of Laplacian operator."""
        if frame is None or frame.size == 0:
            return {"score": 0.0, "status": "N/A"}

        if gray is None:
            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if frame.ndim == 3 else frame
        lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())

        if lap_var < 80.0:
            status = "Blurry"
        elif lap_var < 300.0:
            status = "Moderate"
        else:
            status = "Sharp"

        return {
            "score": round(lap_var, 2),
            "status": status
        }

    @staticmethod
    def calculate_noise(frame: np.ndarray, gray: np.ndarray = None) -> Dict[str, Any]:
        """Estimates high-frequency noise level via median filter absolute difference."""
        if frame is None or frame.size == 0:
            return {"level": 0.0, "status": "N/A"}

        if gray is None:
            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if frame.ndim == 3 else frame
        median_filtered = cv2.medianBlur(gray, 3)
        diff = cv2.absdiff(gray, median_filtered)
        noise_level = float(np.mean(diff))

        if noise_level < 5.0:
            status = "Low"
        elif noise_level < 15.0:
            status = "Moderate"
        else:
            status = "High"

        return {
            "level": round(noise_level, 2),
            "status": status
        }

    @staticmethod
    def calculate_exposure(frame: np.ndarray, gray: np.ndarray = None) -> Dict[str, Any]:
        """Calculates percentages of underexposed (<20) and overexposed (>235) pixels."""
        if frame is None or frame.size == 0:
            return {"underexposed_pct": 0.0, "overexposed_pct": 0.0, "status": "N/A"}

        if gray is None:
            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if frame.ndim == 3 else frame
        total_pixels = float(gray.size)

        under_pct = float(np.sum(gray < 20) / total_pixels * 100.0)
        over_pct = float(np.sum(gray > 235) / total_pixels * 100.0)

        if under_pct > 15.0:
            status = "Underexposed"
        elif over_pct > 15.0:
            status = "Overexposed"
        else:
            status = "Normal"

        return {
            "underexposed_pct": round(under_pct, 1),
            "overexposed_pct": round(over_pct, 1),
            "status": status
        }

    @staticmethod
    def calculate_uniformity(segment_brightnesses: List[float]) -> Dict[str, Any]:
        """Calculates spatial uniformity percentage (0-100%) across spatial grid segments."""
        if not segment_brightnesses:
            return {"score": 100.0, "cv": 0.0, "status": "N/A"}

        mean_val = float(np.mean(segment_brightnesses))
        std_val = float(np.std(segment_brightnesses))

        cv_val = (std_val / mean_val) if mean_val > 0 else 0.0
        score = max(0.0, min(100.0, (1.0 - cv_val) * 100.0))

        if score > 85.0:
            status = "High Uniformity"
        elif score > 65.0:
            status = "Moderate"
        else:
            status = "Non-Uniform"

        return {
            "score": round(score, 1),
            "cv": round(cv_val, 3),
            "status": status
        }
