"""Threaded Video Playback & Frame Controller for VisionGrid.
Handles video loading, frame decoding, play/pause state machine, seeking, and timestamp tracking.
"""

from typing import Optional, Callable
import os
import cv2
import numpy as np
from PySide6.QtCore import QObject, QTimer, Signal


import time

class VideoManager(QObject):
    """Manages OpenCV video file playback, seeking, and frame tick events."""

    frame_tick = Signal(np.ndarray)  # Emitted when a new RGB video frame is ready
    state_changed = Signal(bool)     # Emitted when play/pause state changes (True = Playing)
    position_changed = Signal(int, int, int)  # Emits (current_frame, total_frames, current_ms)
    video_ended = Signal()           # Emitted when video reaches end

    def __init__(self, parent=None):
        super().__init__(parent)
        self._cap: Optional[cv2.VideoCapture] = None
        self._filepath: Optional[str] = None
        self._is_playing: bool = False
        
        self.fps: float = 30.0
        self.total_frames: int = 0
        self.current_frame_idx: int = 0
        self.width: int = 0
        self.height: int = 0
        self.duration_ms: int = 0
        self._play_start_time: float = 0.0
        self._play_start_frame: int = 0

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._read_next_frame)

    def load_video(self, filepath: str) -> bool:
        """Opens a video file and initializes metadata."""
        self.close_video()

        if not os.path.exists(filepath):
            return False

        cap = cv2.VideoCapture(filepath)
        if not cap.isOpened():
            cap.release()
            return False

        self._cap = cap
        self._filepath = filepath
        self.fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        self.total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.duration_ms = int((self.total_frames / self.fps) * 1000) if self.fps > 0 else 0
        self.current_frame_idx = 0

        interval_ms = max(10, int(1000.0 / self.fps))
        self._timer.setInterval(interval_ms)

        # Read initial frame for display
        self.seek_frame(0)
        return True

    def play(self):
        """Starts/resumes video playback."""
        if self._cap is not None and self._cap.isOpened():
            self._is_playing = True
            self._play_start_time = time.time()
            self._play_start_frame = self.current_frame_idx
            self._timer.start()
            self.state_changed.emit(True)

    def pause(self):
        """Pauses video playback on current frame."""
        self._is_playing = False
        self._timer.stop()
        self.state_changed.emit(False)

    def toggle_play(self) -> bool:
        """Toggles between play and pause."""
        if self._is_playing:
            self.pause()
        else:
            self.play()
        return self._is_playing

    def stop(self):
        """Stops video playback and resets timeline to start."""
        self.pause()
        self.seek_frame(0)

    def seek_frame(self, frame_index: int):
        """Seeks directly to specified zero-indexed frame."""
        if self._cap is None or not self._cap.isOpened():
            return

        frame_index = max(0, min(self.total_frames - 1, frame_index))
        self._cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, bgr_frame = self._cap.read()

        if ret and bgr_frame is not None:
            self.current_frame_idx = frame_index
            rgb_frame = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
            current_ms = int((self.current_frame_idx / self.fps) * 1000) if self.fps > 0 else 0
            self.position_changed.emit(self.current_frame_idx, self.total_frames, current_ms)
            self.frame_tick.emit(rgb_frame)

    def step_forward(self):
        """Steps forward 1 frame while paused."""
        self.pause()
        self.seek_frame(self.current_frame_idx + 1)

    def step_backward(self):
        """Steps backward 1 frame while paused."""
        self.pause()
        self.seek_frame(self.current_frame_idx - 1)

    def _read_next_frame(self):
        """Timer tick reading sequential video frames with real-time clock syncing."""
        if self._cap is None or not self._cap.isOpened() or not self._is_playing:
            return

        # Calculate target frame index based on wall-clock elapsed time
        elapsed = time.time() - self._play_start_time
        target_idx = self._play_start_frame + int(elapsed * self.fps)

        if target_idx >= self.total_frames:
            self.pause()
            self.video_ended.emit()
            return

        # If system processing fell behind by more than 1 frame, skip stale frames
        if target_idx > self.current_frame_idx + 1:
            self._cap.set(cv2.CAP_PROP_POS_FRAMES, target_idx)

        ret, bgr_frame = self._cap.read()
        if ret and bgr_frame is not None:
            self.current_frame_idx = int(self._cap.get(cv2.CAP_PROP_POS_FRAMES)) - 1
            rgb_frame = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
            current_ms = int((self.current_frame_idx / self.fps) * 1000) if self.fps > 0 else 0
            self.position_changed.emit(self.current_frame_idx, self.total_frames, current_ms)
            self.frame_tick.emit(rgb_frame)
        else:
            self.pause()
            self.video_ended.emit()

    def get_current_rgb_frame(self) -> Optional[np.ndarray]:
        """Fetches RGB frame at current position."""
        if self._cap is None or not self._cap.isOpened():
            return None
        pos = int(self._cap.get(cv2.CAP_PROP_POS_FRAMES))
        self._cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, pos - 1))
        ret, bgr_frame = self._cap.read()
        if ret and bgr_frame is not None:
            return cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        return None

    def close_video(self):
        """Closes VideoCapture handle safely."""
        self.pause()
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        self._filepath = None
        self.current_frame_idx = 0
        self.total_frames = 0

    @property
    def is_playing(self) -> bool:
        return self._is_playing

    @property
    def is_loaded(self) -> bool:
        return self._cap is not None and self._cap.isOpened()
