"""Custom image rendering canvas widget for PySide6 in VisionGrid.
Preserves image aspect ratio with letterboxing and clean centering.
"""

from typing import Optional
import numpy as np
from PySide6.QtCore import Qt, QRect, Signal
from PySide6.QtGui import QImage, QPixmap, QPainter, QColor, QFont, QPen
from PySide6.QtWidgets import QWidget


from PySide6.QtWidgets import QWidget, QPushButton


class ImageCanvas(QWidget):
    """Widget for rendering the current frame while maintaining strict aspect ratio."""
    toggle_fullscreen_requested = Signal()
    exit_full_view_requested = Signal()
    exit_segment_view_requested = Signal()
    exit_roi_zoom_requested = Signal()
    exit_roi_fullscreen_requested = Signal()
    view_segment_requested = Signal()
    canvas_clicked = Signal(int, int)  # Emits (img_x, img_y) in frame pixel coordinates
    roi_selected = Signal(int, int, int, int)  # Emits (x1, y1, x2, y2) in frame pixel coordinates
    roi_cleared = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._frame: Optional[np.ndarray] = None
        self._pixmap: Optional[QPixmap] = None
        self.is_full_view_active: bool = False
        self.is_segment_view_active: bool = False
        self.is_roi_mode: bool = False
        self.is_roi_enabled: bool = True
        self.is_roi_zoom_active: bool = False
        self.is_roi_fullscreen_active: bool = False
        self.roi_rect_img: Optional[tuple[int, int, int, int]] = None
        self._roi_drag_start: Optional[tuple[int, int]] = None
        self._roi_drag_current: Optional[tuple[int, int]] = None

        self.setMinimumSize(400, 300)
        self.setStyleSheet("background-color: #020617;")
        self.setToolTip("Double-click canvas to inspect selected segment or toggle Full View. Click & drag in ROI mode to select Region of Interest.")

        # Floating Exit Full View Overlay Button
        self.btn_exit_full_view = QPushButton("Exit Full View ✖", self)
        self.btn_exit_full_view.setStyleSheet("""
            QPushButton {
                background-color: #0284c7;
                color: #ffffff;
                border: 1px solid #38bdf8;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #0369a1;
                border-color: #7dd3fc;
            }
        """)
        self.btn_exit_full_view.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_exit_full_view.hide()
        self.btn_exit_full_view.clicked.connect(self.exit_full_view_requested.emit)

        # Floating Exit Segment View Overlay Button
        self.btn_exit_segment_view = QPushButton("Exit Segment View ✖", self)
        self.btn_exit_segment_view.setStyleSheet("""
            QPushButton {
                background-color: #d97706;
                color: #ffffff;
                border: 1px solid #fbbf24;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #b45309;
                border-color: #fef08a;
            }
        """)
        self.btn_exit_segment_view.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_exit_segment_view.hide()
        self.btn_exit_segment_view.clicked.connect(self.exit_segment_view_requested.emit)

        # Floating Exit ROI Zoom Overlay Button
        self.btn_exit_roi_zoom = QPushButton("Exit ROI Zoom ✖", self)
        self.btn_exit_roi_zoom.setStyleSheet("""
            QPushButton {
                background-color: #0284c7;
                color: #ffffff;
                border: 1px solid #38bdf8;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #0369a1;
                border-color: #7dd3fc;
            }
        """)
        self.btn_exit_roi_zoom.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_exit_roi_zoom.hide()
        self.btn_exit_roi_zoom.clicked.connect(self.exit_roi_zoom_requested.emit)

        # Floating Exit ROI Fullscreen Overlay Button
        self.btn_exit_roi_fullscreen = QPushButton("Exit ROI Fullscreen ✖", self)
        self.btn_exit_roi_fullscreen.setStyleSheet("""
            QPushButton {
                background-color: #0d9488;
                color: #ffffff;
                border: 1px solid #2dd4bf;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #0f766e;
                border-color: #99f6e4;
            }
        """)
        self.btn_exit_roi_fullscreen.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_exit_roi_fullscreen.hide()
        self.btn_exit_roi_fullscreen.clicked.connect(self.exit_roi_fullscreen_requested.emit)

    def set_full_view_active(self, active: bool):
        """Show/hide floating exit button when Full View content area mode is toggled."""
        self.is_full_view_active = active
        if active:
            self.btn_exit_full_view.show()
            self.btn_exit_full_view.raise_()
        else:
            self.btn_exit_full_view.hide()
        self._position_exit_button()

    def set_segment_view_active(self, active: bool):
        """Show/hide floating exit button when Segment View mode is toggled."""
        self.is_segment_view_active = active
        if active:
            self.btn_exit_segment_view.show()
            self.btn_exit_segment_view.raise_()
        else:
            self.btn_exit_segment_view.hide()
        self._position_exit_button()

    def set_roi_zoom_active(self, active: bool):
        """Show/hide floating exit button when ROI Zoom mode is toggled."""
        self.is_roi_zoom_active = active
        if active:
            self.btn_exit_roi_zoom.show()
            self.btn_exit_roi_zoom.raise_()
        else:
            self.btn_exit_roi_zoom.hide()
        self._position_exit_button()

    def set_roi_fullscreen_active(self, active: bool):
        """Show/hide floating exit button when ROI Fullscreen mode is toggled."""
        self.is_roi_fullscreen_active = active
        if active:
            self.btn_exit_roi_fullscreen.show()
            self.btn_exit_roi_fullscreen.raise_()
        else:
            self.btn_exit_roi_fullscreen.hide()
        self._position_exit_button()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._position_exit_button()

    def _position_exit_button(self):
        if hasattr(self, 'btn_exit_full_view') and self.btn_exit_full_view.isVisible():
            self.btn_exit_full_view.adjustSize()
            self.btn_exit_full_view.move(self.width() - self.btn_exit_full_view.width() - 15, 15)
        if hasattr(self, 'btn_exit_segment_view') and self.btn_exit_segment_view.isVisible():
            self.btn_exit_segment_view.adjustSize()
            self.btn_exit_segment_view.move(self.width() - self.btn_exit_segment_view.width() - 15, 15)
        if hasattr(self, 'btn_exit_roi_zoom') and self.btn_exit_roi_zoom.isVisible():
            self.btn_exit_roi_zoom.adjustSize()
            self.btn_exit_roi_zoom.move(self.width() - self.btn_exit_roi_zoom.width() - 15, 15)
        if hasattr(self, 'btn_exit_roi_fullscreen') and self.btn_exit_roi_fullscreen.isVisible():
            self.btn_exit_roi_fullscreen.adjustSize()
            self.btn_exit_roi_fullscreen.move(self.width() - self.btn_exit_roi_fullscreen.width() - 15, 15)


    def get_image_coords_from_click(self, cx: int, cy: int) -> Optional[tuple[int, int]]:
        """Maps canvas widget pixel coordinates (cx, cy) to frame pixel coordinates (img_x, img_y)."""
        if self._pixmap is None or self._pixmap.isNull() or self._frame is None:
            return None

        scaled_size = self._pixmap.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ).size()

        offset_x = (self.width() - scaled_size.width()) // 2
        offset_y = (self.height() - scaled_size.height()) // 2

        if offset_x <= cx < offset_x + scaled_size.width() and offset_y <= cy < offset_y + scaled_size.height():
            rel_x = cx - offset_x
            rel_y = cy - offset_y
            img_h, img_w = self._frame.shape[:2]

            img_x = int(rel_x * img_w / scaled_size.width())
            img_y = int(rel_y * img_h / scaled_size.height())

            img_x = max(0, min(img_w - 1, img_x))
            img_y = max(0, min(img_h - 1, img_y))
            return (img_x, img_y)
        return None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            coords = self.get_image_coords_from_click(event.pos().x(), event.pos().y())
            if coords is not None:
                self.canvas_clicked.emit(coords[0], coords[1])
        super().mousePressEvent(event)

    def set_roi_enabled(self, enabled: bool):
        self.is_roi_enabled = enabled
        if not enabled:
            self._roi_drag_start = None
            self._roi_drag_current = None
        self.update()

    def set_roi_mode(self, active: bool):
        self.is_roi_mode = active
        if not active:
            self._roi_drag_start = None
            self._roi_drag_current = None
        self.update()

    def set_roi_rect(self, rect: Optional[tuple[int, int, int, int]]):
        self.roi_rect_img = rect
        self.update()

    def clear_roi(self):
        self.roi_rect_img = None
        self._roi_drag_start = None
        self._roi_drag_current = None
        self.roi_cleared.emit()
        self.update()

    def map_image_rect_to_canvas(self, x1: int, y1: int, x2: int, y2: int) -> Optional[QRect]:
        if self._pixmap is None or self._pixmap.isNull() or self._frame is None:
            return None
        scaled_size = self._pixmap.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ).size()
        offset_x = (self.width() - scaled_size.width()) // 2
        offset_y = (self.height() - scaled_size.height()) // 2
        img_h, img_w = self._frame.shape[:2]
        if img_w <= 0 or img_h <= 0:
            return None

        cx1 = offset_x + int(x1 * scaled_size.width() / img_w)
        cy1 = offset_y + int(y1 * scaled_size.height() / img_h)
        cx2 = offset_x + int(x2 * scaled_size.width() / img_w)
        cy2 = offset_y + int(y2 * scaled_size.height() / img_h)
        return QRect(cx1, cy1, max(1, cx2 - cx1), max(1, cy2 - cy1))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.is_roi_mode and self.is_roi_enabled:
                self._roi_drag_start = (event.pos().x(), event.pos().y())
                self._roi_drag_current = (event.pos().x(), event.pos().y())
                self.update()
            else:
                coords = self.get_image_coords_from_click(event.pos().x(), event.pos().y())
                if coords is not None:
                    self.canvas_clicked.emit(coords[0], coords[1])
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.is_roi_mode and self.is_roi_enabled and self._roi_drag_start is not None:
            self._roi_drag_current = (event.pos().x(), event.pos().y())
            self.update()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.is_roi_mode and self.is_roi_enabled and self._roi_drag_start is not None:
            start_coords = self.get_image_coords_from_click(self._roi_drag_start[0], self._roi_drag_start[1])
            end_coords = self.get_image_coords_from_click(event.pos().x(), event.pos().y())
            if start_coords and end_coords:
                x1 = min(start_coords[0], end_coords[0])
                y1 = min(start_coords[1], end_coords[1])
                x2 = max(start_coords[0], end_coords[0])
                y2 = max(start_coords[1], end_coords[1])
                if (x2 - x1) >= 5 and (y2 - y1) >= 5:
                    self.roi_rect_img = (x1, y1, x2, y2)
                    self.roi_selected.emit(x1, y1, x2, y2)
            self._roi_drag_start = None
            self._roi_drag_current = None
            self.update()
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.view_segment_requested.emit()

    def set_frame(self, frame: Optional[np.ndarray]):
        """Sets an RGB numpy array frame to render."""
        self._frame = frame
        if frame is not None:
            h, w, ch = frame.shape
            bytes_per_line = ch * w
            q_img = QImage(frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
            self._pixmap = QPixmap.fromImage(q_img)
        else:
            self._pixmap = None
        self.update()

    def clear(self):
        """Clears the canvas display."""
        self._frame = None
        self._pixmap = None
        self.roi_rect_img = None
        self._roi_drag_start = None
        self._roi_drag_current = None
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

            # Draw deep dark canvas background
            painter.fillRect(self.rect(), QColor("#020617"))

            if self._pixmap is not None and not self._pixmap.isNull():
                # Calculate aspect ratio scaling & letterboxing
                scaled_pixmap = self._pixmap.scaled(
                    self.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )

                # Center pixmap on canvas
                x = (self.width() - scaled_pixmap.width()) // 2
                y = (self.height() - scaled_pixmap.height()) // 2
                painter.drawPixmap(x, y, scaled_pixmap)

                # Subtle outer border around image
                pen = QPen(QColor("#38bdf8"))
                pen.setWidth(1)
                painter.setPen(pen)
                painter.drawRect(x, y, scaled_pixmap.width() - 1, scaled_pixmap.height() - 1)

                # Render confirmed ROI boundary only when ROI is enabled
                if self.is_roi_enabled and self.roi_rect_img is not None:
                    c_rect = self.map_image_rect_to_canvas(*self.roi_rect_img)
                    if c_rect is not None:
                        painter.fillRect(c_rect, QColor(56, 189, 248, 35))
                        roi_pen = QPen(QColor("#38bdf8"))
                        roi_pen.setWidth(2)
                        painter.setPen(roi_pen)
                        painter.drawRect(c_rect)

                        badge_rect = QRect(c_rect.x(), max(0, c_rect.y() - 22), 85, 20)
                        painter.fillRect(badge_rect, QColor("#0f172a"))
                        painter.setPen(QPen(QColor("#38bdf8")))
                        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                        painter.drawText(badge_rect, Qt.AlignmentFlag.AlignCenter, "ROI [Active]")

                # Render active dragging ROI box only when ROI mode & ROI enabled are active
                if self.is_roi_enabled and self.is_roi_mode and self._roi_drag_start and self._roi_drag_current:
                    dx1 = min(self._roi_drag_start[0], self._roi_drag_current[0])
                    dy1 = min(self._roi_drag_start[1], self._roi_drag_current[1])
                    dw = abs(self._roi_drag_current[0] - self._roi_drag_start[0])
                    dh = abs(self._roi_drag_current[1] - self._roi_drag_start[1])
                    drag_rect = QRect(dx1, dy1, dw, dh)

                    drag_pen = QPen(QColor("#2dd4bf"))
                    drag_pen.setWidth(2)
                    drag_pen.setStyle(Qt.PenStyle.DashLine)
                    painter.setPen(drag_pen)
                    painter.fillRect(drag_rect, QColor(45, 212, 191, 30))
                    painter.drawRect(drag_rect)
            else:
                # Draw elegant placeholder when no frame is active
                painter.setPen(QColor("#38bdf8"))
                font = QFont("Segoe UI", 16, QFont.Weight.Bold)
                painter.setFont(font)
                text = "VisionGrid — Full View Mode"
                subtext = "Start live camera feed or upload an image to begin"
                tiptext = "(Tip: Double-click or press F11 for Fullscreen view)"

                painter.drawText(
                    self.rect().adjusted(0, -40, 0, -40),
                    Qt.AlignmentFlag.AlignCenter,
                    text
                )
                
                sub_font = QFont("Segoe UI", 11)
                painter.setFont(sub_font)
                painter.setPen(QColor("#94a3b8"))
                painter.drawText(
                    self.rect().adjusted(0, 15, 0, 15),
                    Qt.AlignmentFlag.AlignCenter,
                    subtext
                )

                tip_font = QFont("Segoe UI", 10)
                tip_font.setItalic(True)
                painter.setFont(tip_font)
                painter.setPen(QColor("#64748b"))
                painter.drawText(
                    self.rect().adjusted(0, 65, 0, 65),
                    Qt.AlignmentFlag.AlignCenter,
                    tiptext
                )
        finally:
            painter.end()
