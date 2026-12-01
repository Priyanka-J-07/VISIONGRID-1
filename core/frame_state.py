"""Frame state management for non-destructive image pipeline in VisionGrid."""

from typing import Optional
import numpy as np


class FrameState:
    """Manages the three-tier frame pipeline:
    1. original_frame: untouched raw input (camera frame or loaded image file)
    2. processed_frame: image after user-applied filters/enhancements
    3. display_frame: processed_frame with active temporary visual overlays
    """

    def __init__(self):
        self._original_frame: Optional[np.ndarray] = None
        self._processed_frame: Optional[np.ndarray] = None
        self._display_frame: Optional[np.ndarray] = None

    def set_original_frame(self, frame: np.ndarray):
        """Sets a new original frame and resets processed frame to match original."""
        self._original_frame = frame.copy()
        self._processed_frame = frame.copy()
        self._display_frame = frame.copy()

    @property
    def original_frame(self) -> Optional[np.ndarray]:
        return self._original_frame

    @property
    def processed_frame(self) -> Optional[np.ndarray]:
        return self._processed_frame

    @processed_frame.setter
    def processed_frame(self, frame: np.ndarray):
        self._processed_frame = frame.copy()
        self._display_frame = frame.copy()

    def set_processed_frame(self, frame: np.ndarray):
        """Sets processed frame to filtered image version."""
        self._processed_frame = frame.copy()
        self._display_frame = frame.copy()


    @property
    def display_frame(self) -> Optional[np.ndarray]:
        return self._display_frame if self._display_frame is not None else self._processed_frame

    def update_display_frame(self, frame: np.ndarray):
        """Update temporary overlay display frame."""
        self._display_frame = frame

    def reset_processing(self):
        """Reset processed frame back to the untouched original frame."""
        if self._original_frame is not None:
            self._processed_frame = self._original_frame.copy()
            self._display_frame = self._original_frame.copy()

    def clear(self):
        """Clear all frames."""
        self._original_frame = None
        self._processed_frame = None
        self._display_frame = None

    @property
    def has_frame(self) -> bool:
        return self._original_frame is not None
