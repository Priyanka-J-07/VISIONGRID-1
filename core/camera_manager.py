"""Threaded OpenCV camera manager for live feed in PySide6 GUI."""

from typing import Optional
import cv2
import numpy as np
from PySide6.QtCore import QThread, Signal, QMutex, QMutexLocker


class CameraThread(QThread):
    """Background worker thread for fetching live camera frames safely with bounded buffer low-latency frame dropping."""
    frame_received = Signal(np.ndarray)
    camera_error = Signal(str)

    def __init__(self, camera_index: int = 0, width: int = 640, height: int = 480, fps: int = 30, mirror: bool = False):
        super().__init__()
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.fps = fps
        self._mirror = mirror
        self._running = False
        self._busy = False
        self._mutex = QMutex()

    def set_mirror(self, mirror: bool):
        """Enable or disable horizontal mirroring dynamically."""
        with QMutexLocker(self._mutex):
            self._mirror = mirror

    def is_mirrored(self) -> bool:
        with QMutexLocker(self._mutex):
            return self._mirror

    def notify_frame_processed(self):
        """Called when UI thread has finished processing the latest emitted frame."""
        with QMutexLocker(self._mutex):
            self._busy = False

    def run(self):
        cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        if not cap.isOpened():
            # Fallback attempt without CAP_DSHOW
            cap = cv2.VideoCapture(self.camera_index)

        if not cap.isOpened():
            self.camera_error.emit(f"Unable to access camera (Index {self.camera_index}). Please check connection.")
            return

        # Request low-power responsive camera resolution and frame rate
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        cap.set(cv2.CAP_PROP_FPS, self.fps)

        self._running = True
        with QMutexLocker(self._mutex):
            self._busy = False

        sleep_time = max(1, int(1000 / self.fps))

        while self.is_running():
            ret, frame = cap.read()
            if not ret or frame is None:
                self.camera_error.emit("Failed to capture frame from live camera.")
                break

            # Latest-frame bounded buffer strategy:
            # If UI thread is still processing the previous frame, drop this frame emission to avoid backlog queueing
            with QMutexLocker(self._mutex):
                if self._busy:
                    self.msleep(5)
                    continue
                self._busy = True
            
            # If mirror mode is explicitly enabled, horizontally flip camera frame
            if self.is_mirrored():
                frame = cv2.flip(frame, 1)

            # Convert BGR (OpenCV) to RGB for PySide6 rendering
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            self.frame_received.emit(rgb_frame)
            self.msleep(1)

        cap.release()

    def is_running(self) -> bool:
        with QMutexLocker(self._mutex):
            return self._running

    def stop(self):
        with QMutexLocker(self._mutex):
            self._running = False
        self.wait()


class CameraManager:
    """High-level controller for starting, stopping, and managing camera feeds."""
    def __init__(self):
        self._camera_thread: Optional[CameraThread] = None

    def start_camera(self, camera_index: int, on_frame, on_error, mirror: bool = False, width: int = 640, height: int = 480, fps: int = 30) -> bool:
        if self.is_active():
            self.stop_camera()

        self._camera_thread = CameraThread(camera_index=camera_index, width=width, height=height, fps=fps, mirror=mirror)
        self._camera_thread.frame_received.connect(on_frame)
        self._camera_thread.camera_error.connect(on_error)
        self._camera_thread.start()
        return True

    def notify_frame_processed(self):
        """Notifies camera thread that main thread is ready for the newest camera frame."""
        if self._camera_thread is not None:
            self._camera_thread.notify_frame_processed()

    def set_mirror(self, mirror: bool):
        """Update live camera mirror state if active."""
        if self._camera_thread is not None:
            self._camera_thread.set_mirror(mirror)

    def stop_camera(self):
        if self._camera_thread is not None:
            self._camera_thread.stop()
            self._camera_thread = None

    def is_active(self) -> bool:
        return self._camera_thread is not None and self._camera_thread.isRunning()
