"""Video Recording Engine for VisionGrid.
Records live camera/canvas image frames into standard MP4 files without UI chrome.
"""

from typing import Optional
import os
import time
import cv2
import numpy as np
from PySide6.QtCore import QObject, QTimer, Signal


import queue
import threading


class VideoRecorder(QObject):
    """Manages OpenCV VideoWriter lifecycle for live camera recording via a non-blocking worker queue."""

    recording_started = Signal(str)  # Emitted with output filepath
    recording_stopped = Signal(str)  # Emitted with output filepath
    timer_tick = Signal(int)         # Emits elapsed recording time in seconds

    def __init__(self, parent=None):
        super().__init__(parent)
        self._writer: Optional[cv2.VideoWriter] = None
        self._filepath: Optional[str] = None
        self._is_recording: bool = False
        self._start_time: float = 0.0
        self._recorded_frames: int = 0
        self.fps: float = 30.0
        self.width: int = 0
        self.height: int = 0

        self._queue: queue.Queue = queue.Queue(maxsize=15)
        self._worker_thread: Optional[threading.Thread] = None

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_timer_tick)

    def start_recording(self, filepath: str, width: int, height: int, fps: float = 30.0) -> bool:
        """Initializes VideoWriter and starts recording frame sequence."""
        self.stop_recording()

        if width <= 0 or height <= 0:
            return False

        # Ensure target directory exists
        out_dir = os.path.dirname(filepath)
        if out_dir and not os.path.exists(out_dir):
            os.makedirs(out_dir, exist_ok=True)

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(filepath, fourcc, fps, (width, height))

        if not writer.isOpened():
            writer.release()
            return False

        self._writer = writer
        self._filepath = filepath
        self.width = width
        self.height = height
        self.fps = fps
        self._is_recording = True
        self._start_time = time.time()
        self._recorded_frames = 0
        self._queue = queue.Queue(maxsize=15)

        self._worker_thread = threading.Thread(target=self._recording_worker, daemon=True)
        self._worker_thread.start()

        self._timer.start()
        self.recording_started.emit(filepath)
        return True

    def _recording_worker(self):
        """Background thread writing queued RGB frames into MP4 file asynchronously."""
        while True:
            item = self._queue.get()
            if item is None:
                self._queue.task_done()
                break

            try:
                frame = item
                h, w = frame.shape[:2]
                if w != self.width or h != self.height:
                    frame = cv2.resize(frame, (self.width, self.height), interpolation=cv2.INTER_AREA)

                bgr_frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                if self._writer is not None:
                    self._writer.write(bgr_frame)
                    self._recorded_frames += 1
            except Exception:
                pass
            finally:
                self._queue.task_done()

    def write_frame(self, frame: np.ndarray):
        """Queues an RGB frame to the background recording thread without blocking."""
        if not self._is_recording or self._writer is None or frame is None or frame.size == 0:
            return

        try:
            # Put copy into queue; if queue is full, drop frame to avoid UI latency
            self._queue.put_nowait(frame.copy())
        except queue.Full:
            pass

    def stop_recording(self) -> Optional[str]:
        """Flushes buffer, closes VideoWriter handle, and stops timer."""
        if not self._is_recording:
            return None

        self._is_recording = False
        self._timer.stop()

        # Stop worker thread cleanly
        if self._worker_thread is not None:
            self._queue.put(None)
            self._worker_thread.join(timeout=2.0)
            self._worker_thread = None

        path = self._filepath
        if self._writer is not None:
            self._writer.release()
            self._writer = None

        self._filepath = None
        if path:
            self.recording_stopped.emit(path)
        return path

    def _on_timer_tick(self):
        """Timer callback updating elapsed recording seconds."""
        if self._is_recording:
            elapsed = int(time.time() - self._start_time)
            self.timer_tick.emit(elapsed)

    @property
    def is_recording(self) -> bool:
        return self._is_recording

    @property
    def filepath(self) -> Optional[str]:
        return self._filepath
