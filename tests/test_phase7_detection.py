"""Unit tests for Phase 7 Object Detection in VisionGrid."""

import os
import tempfile
import cv2
import numpy as np

from core.constants import DETECTION_DEFAULT_CONF
from core.app_controller import AppController
from segmentation.grid_manager import GridManager
from processing.object_detector import ObjectDetector


def test_1_detector_initialization_and_status():
    status, text = ObjectDetector.get_status_info()
    assert isinstance(status, bool)
    assert isinstance(text, str) and len(text) > 0


def test_2_detector_output_structure():
    frame = np.full((300, 300, 3), 100, dtype=np.uint8)
    cv2.rectangle(frame, (50, 50), (150, 150), (255, 255, 255), -1)
    dets = ObjectDetector.detect(frame, conf_threshold=0.30)

    assert isinstance(dets, list)
    if len(dets) > 0:
        det = dets[0]
        assert "box" in det and len(det["box"]) == 4
        assert "class_name" in det
        assert "confidence" in det
        assert "class_id" in det


def test_3_confidence_threshold_filtering():
    frame = np.full((300, 300, 3), 100, dtype=np.uint8)
    cv2.rectangle(frame, (50, 50), (150, 150), (255, 255, 255), -1)

    dets_low = ObjectDetector.detect(frame, conf_threshold=0.25)
    dets_high = ObjectDetector.detect(frame, conf_threshold=0.95)

    assert len(dets_low) >= len(dets_high)


def test_4_static_image_detection():
    controller = AppController()
    raw = np.full((300, 300, 3), 80, dtype=np.uint8)
    cv2.rectangle(raw, (60, 60), (180, 180), (240, 240, 240), -1)
    controller._process_and_update_frame(raw)

    controller.set_detection_active(True)
    assert controller.is_detection_active
    assert controller.frame_state.display_frame is not None


def test_5_live_camera_detection():
    controller = AppController()
    controller.set_detection_active(True)
    cam_frame = np.full((240, 320, 3), 110, dtype=np.uint8)
    cv2.rectangle(cam_frame, (40, 40), (140, 140), (220, 220, 220), -1)

    controller._on_camera_frame(cam_frame)
    assert controller.frame_state.has_frame
    assert controller.latest_detection_summary["active"] is True


def test_6_video_playback_detection():
    with tempfile.TemporaryDirectory() as tmp_dir:
        v_path = os.path.join(tmp_dir, "det_play_vid.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(v_path, fourcc, 10.0, (200, 200))
        for _ in range(5):
            writer.write(np.full((200, 200, 3), 70, dtype=np.uint8))
        writer.release()

        controller = AppController()
        controller.load_video(v_path)
        controller.set_detection_active(True)

        assert controller.frame_state.has_frame
        assert controller.is_detection_active

        controller.stop_video()
        controller.video_manager.close_video()


def test_7_paused_video_detection():
    with tempfile.TemporaryDirectory() as tmp_dir:
        v_path = os.path.join(tmp_dir, "det_paused_vid.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(v_path, fourcc, 10.0, (200, 200))
        for _ in range(5):
            writer.write(np.full((200, 200, 3), 70, dtype=np.uint8))
        writer.release()

        controller = AppController()
        controller.load_video(v_path)
        controller.pause_video()
        controller.set_detection_active(True)

        assert controller.frame_state.display_frame is not None
        assert not controller.video_manager.is_playing

        controller.stop_video()
        controller.video_manager.close_video()


def test_8_video_seeking_detection_recalculation():
    with tempfile.TemporaryDirectory() as tmp_dir:
        v_path = os.path.join(tmp_dir, "det_seek_vid.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(v_path, fourcc, 10.0, (200, 200))
        for i in range(5):
            f = np.full((200, 200, 3), (i + 1) * 35, dtype=np.uint8)
            writer.write(f)
        writer.release()

        controller = AppController()
        controller.load_video(v_path)
        controller.pause_video()
        controller.set_detection_active(True)

        controller.seek_video(3)
        assert controller.frame_state.display_frame is not None

        controller.stop_video()
        controller.video_manager.close_video()


def test_9_grid_compatibility_mapping():
    gm = GridManager(3, 3)
    dummy_dets = [{"box": [150, 150, 200, 200], "class_name": "laptop", "confidence": 0.85, "class_id": 0}]
    mapped = ObjectDetector.map_detections_to_grid(dummy_dets, gm, 300, 300)

    assert len(mapped) == 1
    assert mapped[0]["cell_id"] == "S5"


def test_10_selected_cell_roi_object_attribution():
    controller = AppController()
    raw = np.full((300, 300, 3), 100, dtype=np.uint8)
    cv2.rectangle(raw, (120, 120), (180, 180), (250, 250, 250), -1)
    controller._process_and_update_frame(raw)

    controller.set_grid_preset("3x3")
    controller.select_segment_at_pixel(150, 150)  # S5
    controller.set_detection_active(True)

    summary = controller.latest_detection_summary
    assert "selected_region_objects" in summary


def test_11_segment_full_view_detection():
    controller = AppController()
    raw = np.full((300, 300, 3), 100, dtype=np.uint8)
    controller._process_and_update_frame(raw)

    controller.set_grid_preset("3x3")
    controller.select_segment_at_pixel(150, 150)  # S5
    controller.set_detection_active(True)
    controller.enter_segment_view()

    assert controller.is_segment_view_active
    assert controller.frame_state.display_frame is not None


def test_12_mirror_camera_coordinate_handling():
    frame = np.full((200, 200, 3), 100, dtype=np.uint8)
    dets = [{"box": [10, 10, 50, 50], "class_name": "person", "confidence": 0.90, "class_id": 0}]

    overlay_natural, _ = ObjectDetector.render_detection_overlay(frame, dets, is_mirrored=False)
    overlay_mirrored, _ = ObjectDetector.render_detection_overlay(frame, dets, is_mirrored=True)

    assert overlay_natural.shape == overlay_mirrored.shape
    assert not np.array_equal(overlay_natural, overlay_mirrored)


def test_13_non_destructive_architecture_guarantee():
    controller = AppController()
    raw = np.full((200, 200, 3), 140, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.set_detection_active(True)

    assert controller.frame_state.original_frame is not None
    assert np.all(controller.frame_state.original_frame == 140)


def test_14_heatmap_and_detection_coexistence():
    controller = AppController()
    raw = np.full((300, 300, 3), 120, dtype=np.uint8)
    cv2.rectangle(raw, (50, 50), (200, 200), (240, 240, 240), -1)
    controller._process_and_update_frame(raw)

    controller.set_heatmap_active(True)
    controller.set_detection_active(True)

    assert controller.is_heatmap_active
    assert controller.is_detection_active
    assert controller.frame_state.display_frame is not None


def test_15_controller_integration_signals():
    controller = AppController()
    raw = np.full((200, 200, 3), 100, dtype=np.uint8)
    controller._process_and_update_frame(raw)

    signal_received = []

    def handle_det(summary):
        signal_received.append(summary)

    controller.detection_updated.connect(handle_det)
    controller.set_detection_active(True)

    assert len(signal_received) > 0



def test_16_fallback_detector_error_handling():
    frame = np.full((150, 150, 3), 50, dtype=np.uint8)
    dets = ObjectDetector._fallback_detect(frame, conf_threshold=0.30)
    assert isinstance(dets, list)


def test_17_clear_detections_pipeline():
    controller = AppController()
    raw = np.full((200, 200, 3), 100, dtype=np.uint8)
    controller._process_and_update_frame(raw)
    controller.set_detection_active(True)

    controller.clear_detections()
    assert not controller.is_detection_active
    assert controller.latest_detection_summary["count"] == 0


def test_18_objects_button_enabled():
    from ui.controls_panel import ControlsPanel
    cp = ControlsPanel()
    assert cp.btn_obj.isEnabled() is True


def test_19_objects_click_shows_panel():
    from PySide6.QtWidgets import QApplication
    from ui.main_window import MainWindow
    app = QApplication.instance() or QApplication([])

    ctrl = AppController()
    win = MainWindow(ctrl)
    win.show()

    assert not win.detection_panel.isVisible()
    win.controls_panel.btn_obj.click()

    assert win.detection_panel.isVisible()
    assert ctrl.is_detection_active
    assert "FALLBACK" in win.detection_panel.lbl_status.text() or "YOLO" in win.detection_panel.lbl_status.text()

    win.close()


def test_20_fallback_detector_produces_visible_detections():
    frame = np.full((300, 300, 3), 50, dtype=np.uint8)
    cv2.rectangle(frame, (50, 50), (150, 220), (220, 220, 220), -1)  # Distinct vertical shape (bottle/person)
    dets = ObjectDetector._fallback_detect(frame, conf_threshold=0.30)

    assert len(dets) > 0
    assert "box" in dets[0]
    assert dets[0]["confidence"] >= 0.30


def test_21_rendering_overlay_draws_bounding_boxes():
    frame = np.full((200, 200, 3), 40, dtype=np.uint8)
    dets = [{"box": [30, 30, 100, 100], "class_name": "person", "confidence": 0.85, "class_id": 0}]

    rendered, summary = ObjectDetector.render_detection_overlay(frame, dets)

    assert summary["count"] == 1
    assert "person" in summary["classes"]
    assert summary["max_conf"] == 85.0
    assert not np.array_equal(rendered, frame)  # Pixels were modified with bounding box


def test_22_sidebar_detection_metrics_update():
    from ui.status_panel import StatusPanel
    sp = StatusPanel()
    summary = {
        "active": True,
        "count": 2,
        "classes": ["person", "laptop"],
        "max_conf": 92.5,
        "selected_region_objects": ["person (92%)"]
    }
    sp.update_detection_info(summary)

    assert sp.lbl_det_state.text() == "ON"
    assert sp.lbl_objects.text() == "2"
    assert "person" in sp.lbl_classes.text()
    assert sp.lbl_top_conf.text() == "92.5%"
    assert "person (92%)" in sp.lbl_region_objs.text()

