"""Non-destructive Image Processing & Enhancement Engine for VisionGrid.
Provides Bilateral Denoising, Unsharp Mask Sharpening, Gamma Correction, Auto Exposure,
Gray World White Balance, High-Quality Upscaling, and Research Enhancement Presets.
All operations operate non-destructively on RGB uint8 frame arrays.
"""

from typing import Dict, Any, Optional
import cv2
import numpy as np

from core.constants import (
    FILTER_NONE, FILTER_BRIGHTNESS, FILTER_CONTRAST, FILTER_GRAYSCALE,
    FILTER_BLUR, FILTER_SHARPEN, FILTER_EDGE, FILTER_CLAHE,
    FILTER_DENOISE, FILTER_GAMMA, FILTER_AUTO_EXPOSURE, FILTER_WHITE_BALANCE, FILTER_UPSCALE,
    PRESET_ORIGINAL, PRESET_WEBCAM, PRESET_LOW_LIGHT, PRESET_DETAIL,
    PRESET_NOISE_REDUCTION, PRESET_HIGH_CONTRAST, PRESET_CUSTOM
)


class ImageProcessor:
    """Provides modular non-destructive OpenCV image processing and enhancement algorithms."""

    @staticmethod
    def apply_filter(frame: np.ndarray, filter_type: str, params: Optional[Dict[str, Any]] = None) -> np.ndarray:
        """Applies specified filter_type with optional params dict on an RGB frame."""
        if frame is None or frame.size == 0 or filter_type == FILTER_NONE or not filter_type:
            return frame

        params = params or {}
        
        if filter_type == FILTER_BRIGHTNESS:
            value = params.get("brightness", 30)
            return ImageProcessor.apply_brightness(frame, value)
            
        elif filter_type == FILTER_CONTRAST:
            factor = params.get("contrast", 1.5)
            return ImageProcessor.apply_contrast(frame, factor)
            
        elif filter_type == FILTER_GRAYSCALE:
            return ImageProcessor.apply_grayscale(frame)
            
        elif filter_type == FILTER_BLUR:
            ksize = params.get("kernel_size", 9)
            return ImageProcessor.apply_blur(frame, ksize)
            
        elif filter_type == FILTER_SHARPEN:
            amount = params.get("amount", 1.0)
            return ImageProcessor.apply_sharpen(frame, amount)
            
        elif filter_type == FILTER_EDGE:
            t1 = params.get("threshold1", 100)
            t2 = params.get("threshold2", 200)
            return ImageProcessor.apply_edge_detection(frame, t1, t2)
            
        elif filter_type == FILTER_CLAHE:
            clip = params.get("clip_limit", 3.0)
            grid = params.get("tile_size", 8)
            return ImageProcessor.apply_clahe(frame, clip, grid)

        elif filter_type == FILTER_DENOISE:
            strength = params.get("strength", 25)
            return ImageProcessor.apply_denoise(frame, strength)

        elif filter_type == FILTER_GAMMA:
            gamma = params.get("gamma", 1.2)
            return ImageProcessor.apply_gamma(frame, gamma)

        elif filter_type == FILTER_AUTO_EXPOSURE:
            return ImageProcessor.apply_auto_exposure(frame)

        elif filter_type == FILTER_WHITE_BALANCE:
            return ImageProcessor.apply_auto_white_balance(frame)

        elif filter_type == FILTER_UPSCALE:
            scale = params.get("scale", 1.5)
            return ImageProcessor.apply_upscale(frame, scale)

        return frame

    @staticmethod
    def apply_preset(frame: np.ndarray, preset_name: str, params: Optional[Dict[str, Any]] = None) -> np.ndarray:
        """Applies a multi-stage research enhancement preset to low-quality camera/video frames."""
        if frame is None or frame.size == 0 or preset_name == PRESET_ORIGINAL:
            return frame

        out = frame.copy()
        params = params or {}

        if preset_name == PRESET_WEBCAM:
            # Low-Quality Webcam: Denoise -> Gamma Correction -> CLAHE -> Mild Sharpening
            denoise_strength = params.get("denoise", 25)
            gamma_val = params.get("gamma", 1.2)
            clahe_clip = params.get("clahe", 2.0)
            sharpen_amount = params.get("sharpen", 0.6)

            out = ImageProcessor.apply_denoise(out, denoise_strength)
            out = ImageProcessor.apply_gamma(out, gamma_val)
            out = ImageProcessor.apply_clahe(out, clahe_clip)
            out = ImageProcessor.apply_sharpen(out, sharpen_amount)

        elif preset_name == PRESET_LOW_LIGHT:
            # Low-Light: Auto Exposure -> Gamma Correction -> Denoise
            out = ImageProcessor.apply_auto_exposure(out)
            out = ImageProcessor.apply_gamma(out, params.get("gamma", 1.4))
            out = ImageProcessor.apply_denoise(out, params.get("denoise", 30))

        elif preset_name == PRESET_DETAIL:
            # Detail Enhancement: Unsharp Mask -> CLAHE
            out = ImageProcessor.apply_sharpen(out, params.get("sharpen", 1.2))
            out = ImageProcessor.apply_clahe(out, params.get("clahe", 2.5))

        elif preset_name == PRESET_NOISE_REDUCTION:
            # Noise Reduction: Bilateral Denoise -> Median Blur
            out = ImageProcessor.apply_denoise(out, params.get("denoise", 40))
            out = cv2.medianBlur(out, 3)

        elif preset_name == PRESET_HIGH_CONTRAST:
            # High Contrast: Contrast boost -> CLAHE
            out = ImageProcessor.apply_contrast(out, params.get("contrast", 1.4))
            out = ImageProcessor.apply_clahe(out, params.get("clahe", 3.0))

        elif preset_name == PRESET_CUSTOM:
            filter_type = params.get("filter_type", FILTER_NONE)
            out = ImageProcessor.apply_filter(out, filter_type, params)

        return out

    @staticmethod
    def apply_brightness(frame: np.ndarray, value: int) -> np.ndarray:
        """Adjusts brightness by adding/subtracting scalar offset (-100 to +100)."""
        return cv2.convertScaleAbs(frame, alpha=1.0, beta=value)

    @staticmethod
    def apply_contrast(frame: np.ndarray, factor: float) -> np.ndarray:
        """Adjusts contrast by multiplying pixel values by factor (0.2x to 3.0x)."""
        return cv2.convertScaleAbs(frame, alpha=factor, beta=0)

    @staticmethod
    def apply_grayscale(frame: np.ndarray) -> np.ndarray:
        """Converts RGB image to Grayscale and returns 3-channel RGB representation."""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)

    @staticmethod
    def apply_blur(frame: np.ndarray, kernel_size: int = 9) -> np.ndarray:
        """Applies Gaussian Blur with odd kernel size (3, 5, 7, 9, 15, ...)."""
        k = max(3, kernel_size if kernel_size % 2 == 1 else kernel_size + 1)
        return cv2.GaussianBlur(frame, (k, k), 0)

    @staticmethod
    def apply_sharpen(frame: np.ndarray, amount: float = 1.0) -> np.ndarray:
        """Applies edge-aware unsharp mask sharpening filter."""
        blurred = cv2.GaussianBlur(frame, (0, 0), 3)
        sharpened = cv2.addWeighted(frame, 1.0 + amount, blurred, -amount, 0)
        return np.clip(sharpened, 0, 255).astype(np.uint8)

    @staticmethod
    def apply_edge_detection(frame: np.ndarray, threshold1: int = 100, threshold2: int = 200) -> np.ndarray:
        """Applies Canny edge detection and returns 3-channel RGB edge map."""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, threshold1, threshold2)
        return cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)

    @staticmethod
    def apply_clahe(frame: np.ndarray, clip_limit: float = 3.0, tile_size: int = 8) -> np.ndarray:
        """Applies Contrast Limited Adaptive Histogram Equalization (CLAHE) on L channel of LAB space."""
        lab = cv2.cvtColor(frame, cv2.COLOR_RGB2LAB)
        l_channel, a_channel, b_channel = cv2.split(lab)
        
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_size, tile_size))
        cl_channel = clahe.apply(l_channel)
        
        limg = cv2.merge((cl_channel, a_channel, b_channel))
        return cv2.cvtColor(limg, cv2.COLOR_LAB2RGB)

    @staticmethod
    def apply_denoise(frame: np.ndarray, strength: int = 25) -> np.ndarray:
        """Applies edge-preserving Bilateral Filter to smooth noise while preserving sharp boundaries."""
        d = 5
        sigma = float(max(5, strength))
        return cv2.bilateralFilter(frame, d=d, sigmaColor=sigma, sigmaSpace=sigma)

    @staticmethod
    def apply_gamma(frame: np.ndarray, gamma: float = 1.2) -> np.ndarray:
        """Applies fast non-linear Gamma Correction lookup table transform."""
        inv_gamma = 1.0 / max(0.1, gamma)
        table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in np.arange(0, 256)]).astype("uint8")
        return cv2.LUT(frame, table)

    @staticmethod
    def apply_auto_exposure(frame: np.ndarray) -> np.ndarray:
        """Performs percentile stretching (1% to 99%) on luminance to correct under/over exposure."""
        lab = cv2.cvtColor(frame, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)

        p_low, p_high = np.percentile(l, (1, 99))
        if p_high > p_low:
            l_stretched = np.clip((l - p_low) * (255.0 / (p_high - p_low)), 0, 255).astype(np.uint8)
        else:
            l_stretched = l

        merged = cv2.merge((l_stretched, a, b))
        return cv2.cvtColor(merged, cv2.COLOR_LAB2RGB)

    @staticmethod
    def apply_auto_white_balance(frame: np.ndarray) -> np.ndarray:
        """Applies Gray World automatic white-balance correction algorithm."""
        b_avg = np.mean(frame[:, :, 0])
        g_avg = np.mean(frame[:, :, 1])
        r_avg = np.mean(frame[:, :, 2])

        gray_avg = (b_avg + g_avg + r_avg) / 3.0
        if b_avg == 0 or g_avg == 0 or r_avg == 0:
            return frame

        k_r = gray_avg / r_avg
        k_g = gray_avg / g_avg
        k_b = gray_avg / b_avg

        out = frame.astype(np.float32)
        out[:, :, 0] = np.clip(out[:, :, 0] * k_b, 0, 255)
        out[:, :, 1] = np.clip(out[:, :, 1] * k_g, 0, 255)
        out[:, :, 2] = np.clip(out[:, :, 2] * k_r, 0, 255)
        return out.astype(np.uint8)

    @staticmethod
    def apply_upscale(frame: np.ndarray, scale: float = 1.5) -> np.ndarray:
        """Applies high-quality Lanczos / Cubic interpolation for enlarged presentation inspection."""
        h, w = frame.shape[:2]
        new_w = int(round(w * scale))
        new_h = int(round(h * scale))
        return cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
