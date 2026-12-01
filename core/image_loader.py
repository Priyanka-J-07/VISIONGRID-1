"""Image file loading module for VisionGrid."""

import os
from typing import Optional, Tuple
import cv2
import numpy as np
from core.constants import SUPPORTED_IMAGE_EXTENSIONS


class ImageLoader:
    """Loads and validates static image files from disk."""

    @staticmethod
    def load_image(filepath: str) -> Tuple[Optional[np.ndarray], Optional[str]]:
        """Loads an image file, converts it to RGB numpy array.
        Returns (frame, error_message).
        """
        if not os.path.exists(filepath):
            return None, f"File does not exist: {filepath}"

        ext = os.path.splitext(filepath)[1].lower()
        if ext not in SUPPORTED_IMAGE_EXTENSIONS:
            return None, f"Unsupported file extension '{ext}'. Supported: {', '.join(SUPPORTED_IMAGE_EXTENSIONS)}"

        try:
            # cv2.imread doesn't support unicode file paths well on Windows, using imdecode
            image_data = np.fromfile(filepath, dtype=np.uint8)
            img = cv2.imdecode(image_data, cv2.IMREAD_COLOR)

            if img is None:
                return None, f"Failed to decode image file: {filepath}"

            # Convert BGR to RGB
            rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            return rgb_img, None
        except Exception as e:
            return None, f"Error loading image: {str(e)}"
