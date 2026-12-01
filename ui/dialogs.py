"""Dialog utilities for file picking and user feedback popups in VisionGrid."""

from typing import Optional
from PySide6.QtWidgets import QFileDialog, QMessageBox, QWidget
from core.constants import SUPPORTED_IMAGE_EXTENSIONS, SUPPORTED_VIDEO_EXTENSIONS


class DialogUtils:
    """Helper functions for UI dialogs."""

    @staticmethod
    def get_image_file(parent: Optional[QWidget] = None) -> Optional[str]:
        """Opens a file dialog to select an image."""
        ext_filter = f"Image Files ({' '.join(['*' + ext for ext in SUPPORTED_IMAGE_EXTENSIONS])})"
        filepath, _ = QFileDialog.getOpenFileName(
            parent,
            "VisionGrid — Select Image File",
            "",
            ext_filter
        )
        return filepath if filepath else None

    @staticmethod
    def get_video_file(parent: Optional[QWidget] = None) -> Optional[str]:
        """Opens a file dialog to select a video file."""
        ext_filter = f"Video Files ({' '.join(['*' + ext for ext in SUPPORTED_VIDEO_EXTENSIONS])})"
        filepath, _ = QFileDialog.getOpenFileName(
            parent,
            "VisionGrid — Select Video File",
            "",
            ext_filter
        )
        return filepath if filepath else None

    @staticmethod
    def get_save_video_file(parent: Optional[QWidget] = None) -> Optional[str]:
        """Opens a file dialog to choose output MP4 video save location."""
        filepath, _ = QFileDialog.getSaveFileName(
            parent,
            "VisionGrid — Choose Video Recording Output Path",
            "recording.mp4",
            "MP4 Video (*.mp4);;All Files (*.*)"
        )
        return filepath if filepath else None


    @staticmethod
    def show_error(parent: Optional[QWidget], title: str, message: str):
        """Displays an error message box."""
        msg_box = QMessageBox(parent)
        msg_box.setIcon(QMessageBox.Icon.Critical)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setStyleSheet("background-color: #1e293b; color: #f8fafc;")
        msg_box.exec()

    @staticmethod
    def show_info(parent: Optional[QWidget], title: str, message: str):
        """Displays an informational message box."""
        msg_box = QMessageBox(parent)
        msg_box.setIcon(QMessageBox.Icon.Information)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setStyleSheet("background-color: #1e293b; color: #f8fafc;")
        msg_box.exec()
