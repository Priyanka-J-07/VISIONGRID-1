"""Video Playback & Recording Control Panel for VisionGrid.
Provides Play/Pause, Stop, Timeline Seeking slider, Timestamp labels, Frame Stepping, and REC indicator badge.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QSlider, QLabel, QFrame


class VideoControlsPanel(QWidget):
    """Sub-toolbar for video playback navigation and recording timer indicator."""

    play_clicked = Signal()
    pause_clicked = Signal()
    toggle_play_clicked = Signal()
    stop_clicked = Signal()
    seek_requested = Signal(int)       # Emits target frame_index
    step_forward_clicked = Signal()
    step_backward_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.total_frames: int = 0
        self.fps: float = 30.0
        self._is_user_seeking: bool = False

        self.setStyleSheet("""
            QWidget {
                background-color: #0f172a;
                border-top: 1px solid #1e293b;
            }
            QPushButton {
                background-color: #1e293b;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: 600;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #334155;
                border-color: #38bdf8;
                color: #ffffff;
            }
            QPushButton#btn_play {
                background-color: #0284c7;
                border-color: #38bdf8;
                color: #ffffff;
            }
            QPushButton#btn_play:hover {
                background-color: #0369a1;
            }
            QPushButton#btn_pause {
                background-color: #d97706;
                border-color: #fbbf24;
                color: #ffffff;
            }
            QPushButton#btn_pause:hover {
                background-color: #b45309;
            }
            QSlider::groove:horizontal {
                border: 1px solid #334155;
                height: 6px;
                background: #1e293b;
                border-radius: 3px;
            }
            QSlider::sub-page:horizontal {
                background: #38bdf8;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #f8fafc;
                border: 2px solid #38bdf8;
                width: 14px;
                margin-top: -5px;
                margin-bottom: -5px;
                border-radius: 7px;
            }
            QSlider::handle:horizontal:hover {
                background: #38bdf8;
            }
            QLabel {
                font-size: 11px;
                color: #cbd5e1;
                font-weight: 600;
            }
            QLabel#lbl_rec {
                background-color: #991b1b;
                color: #ffffff;
                border: 1px solid #ef4444;
                border-radius: 4px;
                padding: 4px 8px;
                font-weight: bold;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(8)

        # Play / Pause Toggle Button
        self.btn_play_pause = QPushButton("▶ Play")
        self.btn_play_pause.setObjectName("btn_play")
        self.btn_play_pause.clicked.connect(self.toggle_play_clicked.emit)

        # Stop Button
        self.btn_stop = QPushButton("⏹ Stop")
        self.btn_stop.clicked.connect(self.stop_clicked.emit)

        # Frame Step Buttons
        self.btn_step_prev = QPushButton("⏮ Step")
        self.btn_step_prev.clicked.connect(self.step_backward_clicked.emit)

        self.btn_step_next = QPushButton("⏭ Step")
        self.btn_step_next.clicked.connect(self.step_forward_clicked.emit)

        # Video Timeline Seek Slider
        self.seek_slider = QSlider(Qt.Orientation.Horizontal)
        self.seek_slider.setRange(0, 100)
        self.seek_slider.sliderPressed.connect(self._on_slider_pressed)
        self.seek_slider.sliderReleased.connect(self._on_slider_released)
        self.seek_slider.valueChanged.connect(self._on_slider_value_changed)

        # Timestamp Label (00:00 / 00:00)
        self.lbl_time = QLabel("00:00 / 00:00")
        self.lbl_time.setMinimumWidth(90)

        # Recording REC Badge Indicator (Hidden by default)
        self.lbl_rec = QLabel("● REC 00:00")
        self.lbl_rec.setObjectName("lbl_rec")
        self.lbl_rec.hide()

        layout.addWidget(self.btn_play_pause)
        layout.addWidget(self.btn_stop)
        layout.addWidget(self.btn_step_prev)
        layout.addWidget(self.btn_step_next)
        layout.addWidget(self.seek_slider, stretch=1)
        layout.addWidget(self.lbl_time)
        layout.addWidget(self.lbl_rec)

    def set_playback_state(self, is_playing: bool):
        """Updates Play/Pause button visual appearance."""
        if is_playing:
            self.btn_play_pause.setText("⏸ Pause")
            self.btn_play_pause.setObjectName("btn_pause")
        else:
            self.btn_play_pause.setText("▶ Play")
            self.btn_play_pause.setObjectName("btn_play")
        self.btn_play_pause.setStyle(self.btn_play_pause.style())

    def set_video_info(self, total_frames: int, fps: float):
        """Initializes timeline slider range and video metadata."""
        self.total_frames = total_frames
        self.fps = fps or 30.0
        self.seek_slider.setRange(0, max(0, total_frames - 1))
        self.update_position(0, total_frames, 0)

    def update_position(self, current_frame: int, total_frames: int, current_ms: int):
        """Updates slider thumb position and formatted duration label."""
        if not self._is_user_seeking:
            self.seek_slider.setValue(current_frame)

        cur_sec = int(current_ms / 1000)
        total_sec = int((total_frames / self.fps)) if self.fps > 0 else 0

        cur_str = f"{cur_sec // 60:02d}:{cur_sec % 60:02d}"
        tot_str = f"{total_sec // 60:02d}:{total_sec % 60:02d}"
        self.lbl_time.setText(f"{cur_str} / {tot_str}")

    def set_recording_state(self, is_recording: bool, elapsed_seconds: int = 0):
        """Shows/hides and updates live camera REC recording indicator."""
        if is_recording:
            mins = elapsed_seconds // 60
            secs = elapsed_seconds % 60
            self.lbl_rec.setText(f"● REC {mins:02d}:{secs:02d}")
            self.lbl_rec.show()
        else:
            self.lbl_rec.hide()

    def _on_slider_pressed(self):
        self._is_user_seeking = True

    def _on_slider_released(self):
        self._is_user_seeking = False
        self.seek_requested.emit(self.seek_slider.value())

    def _on_slider_value_changed(self, value: int):
        if self._is_user_seeking:
            self.seek_requested.emit(value)
