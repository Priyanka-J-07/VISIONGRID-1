"""Standalone test runner for VisionGrid (Phases 1, 2, 3 & 4)."""

import sys
import os

# Ensure current directory is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.test_phase1 import (
    test_frame_state_three_tier_pipeline,
    test_image_loader_unsupported_ext,
    test_app_controller_initial_state,
    test_camera_orientation_defaults_and_mirror_toggle,
    test_image_canvas_rendering_and_font_safety,
    test_full_view_canvas_expansion_and_restore
)
from tests.test_phase2 import (
    test_grid_manager_presets_and_cells,
    test_grid_manager_custom_dimensions,
    test_grid_overlay_drawing_non_destructive,
    test_grid_manager_cell_selection_and_highlight,
    test_app_controller_segment_selection_and_show_hide,
    test_app_controller_grid_methods,
    test_segment_full_view_cropping_and_restore
)
from tests.test_phase3 import (
    test_segment_selection_accuracy,
    test_s_number_mapping,
    test_roi_accuracy,
    test_segment_enlargement,
    test_enter_exit_segment_view,
    test_camera_updating_live_segment,
    test_non_destructive_frame_state,
    test_custom_roi_selection_and_extraction
)
from tests.test_phase4_processing import (
    test_brightness_filter,
    test_contrast_filter,
    test_grayscale_filter,
    test_blur_filter,
    test_sharpen_filter,
    test_edge_detection_filter,
    test_clahe_filter,
    test_controller_filter_pipeline_and_non_destructive
)
from tests.test_phase4_video import (
    test_video_manager_loading_and_seeking,
    test_app_controller_video_pipeline
)
from tests.test_phase4_recording import (
    test_video_recorder_start_stop,
    test_app_controller_recording_workflow
)
from tests.test_phase5_analysis import (
    test_brightness_calculation,
    test_contrast_calculation,
    test_sharpness_calculation,
    test_noise_calculation,
    test_exposure_calculation,
    test_uniformity_calculation,
    test_whole_image_and_per_segment_analysis,
    test_app_controller_quality_analysis_non_destructive,
    test_video_and_seeking_quality_analysis
)
from tests.test_phase5_enhancement import (
    test_1_brightness_enhancement,
    test_2_contrast_enhancement,
    test_3_gamma_correction,
    test_4_denoising,
    test_5_unsharp_mask_sharpening,
    test_6_clahe_enhancement,
    test_7_auto_exposure_correction,
    test_8_image_upscaling,
    test_9_research_preset_webcam,
    test_10_original_frame_preservation,
    test_11_processed_frame_generation,
    test_12_reset_enhancement,
    test_13_before_after_comparison_state,
    test_14_live_camera_enhancement_pipeline,
    test_15_uploaded_video_enhancement,
    test_16_paused_video_enhancement,
    test_17_seeking_timeline_enhancement,
    test_18_segment_enhancement,
    test_19_segment_roi_accuracy,
    test_20_segment_full_view_enhancement,
    test_21_quality_metrics_before_enhancement,
    test_22_quality_metrics_after_enhancement,
    test_23_non_destructive_architecture_guarantee,
    test_24_application_startup
)
from tests.test_phase6_heatmaps import (
    test_1_heatmap_generation_brightness,
    test_2_heatmap_generation_contrast,
    test_3_heatmap_generation_sharpness,
    test_4_heatmap_generation_noise,
    test_5_heatmap_generation_exposure,
    test_6_heatmap_generation_uniformity,
    test_7_colormap_palettes,
    test_8_grid_presets_and_custom_grids,
    test_9_non_destructive_overlay_guarantee,
    test_10_live_camera_heatmap_update,
    test_11_video_playback_heatmap,
    test_12_paused_video_heatmap,
    test_13_video_seeking_heatmap_recalculation,
    test_14_segment_selection_compatibility,
    test_15_segment_full_view_heatmap_accuracy,
    test_16_metric_classification_badges,
    test_17_toolbar_cleanup_uniformity_button_removed
)
from tests.test_phase7_detection import (
    test_1_detector_initialization_and_status,
    test_2_detector_output_structure,
    test_3_confidence_threshold_filtering,
    test_4_static_image_detection,
    test_5_live_camera_detection,
    test_6_video_playback_detection,
    test_7_paused_video_detection,
    test_8_video_seeking_detection_recalculation,
    test_9_grid_compatibility_mapping,
    test_10_selected_cell_roi_object_attribution,
    test_11_segment_full_view_detection,
    test_12_mirror_camera_coordinate_handling,
    test_13_non_destructive_architecture_guarantee,
    test_14_heatmap_and_detection_coexistence,
    test_15_controller_integration_signals,
    test_16_fallback_detector_error_handling,
    test_17_clear_detections_pipeline,
    test_18_objects_button_enabled,
    test_19_objects_click_shows_panel,
    test_20_fallback_detector_produces_visible_detections,
    test_21_rendering_overlay_draws_bounding_boxes,
    test_22_sidebar_detection_metrics_update
)



def run_all_tests():
    print("=" * 60)
    print("RUNNING VISIONGRID AUTOMATED TEST SUITE (PHASES 1, 2, 3, 4, 5, 6 & 7)")
    print("=" * 60)

    try:
        print("[TEST 1] Testing FrameState three-tier pipeline...")
        test_frame_state_three_tier_pipeline()
        print(" -> PASSED!")


        print("[TEST 2] Testing ImageLoader extension validation...")
        test_image_loader_unsupported_ext()
        print(" -> PASSED!")

        print("[TEST 3] Testing AppController initial state & dimensions...")
        test_app_controller_initial_state()
        print(" -> PASSED!")

        print("[TEST 4] Testing Camera Orientation Defaults (Natural View) & Mirror Toggle...")
        test_camera_orientation_defaults_and_mirror_toggle()
        print(" -> PASSED!")

        print("[TEST 5] Testing ImageCanvas rendering & QFont/QPainter safety...")
        test_image_canvas_rendering_and_font_safety()
        print(" -> PASSED!")

        print("[TEST 6] Testing Full View canvas area expansion & normal layout restore...")
        test_full_view_canvas_expansion_and_restore()
        print(" -> PASSED!")

        print("[TEST 7] Testing GridManager presets (2x2, 3x3, 4x4) & cell bounds...")
        test_grid_manager_presets_and_cells()
        print(" -> PASSED!")

        print("[TEST 8] Testing GridManager custom dimensions (e.g. 2x5)...")
        test_grid_manager_custom_dimensions()
        print(" -> PASSED!")

        print("[TEST 9] Testing GridOverlay drawing non-destructive behavior...")
        test_grid_overlay_drawing_non_destructive()
        print(" -> PASSED!")

        print("[TEST 10] Testing GridManager cell selection & highlight rendering...")
        test_grid_manager_cell_selection_and_highlight()
        print(" -> PASSED!")

        print("[TEST 11] Testing AppController segment selection & show/hide controls...")
        test_app_controller_segment_selection_and_show_hide()
        print(" -> PASSED!")

        print("[TEST 12] Testing AppController grid segmentation methods & state...")
        test_app_controller_grid_methods()
        print(" -> PASSED!")

        print("[TEST 13] Testing Segment Full View ROI cropping & state restoration...")
        test_segment_full_view_cropping_and_restore()
        print(" -> PASSED!")

        print("[TEST 14] Testing Phase 3 Segment Selection Accuracy...")
        test_segment_selection_accuracy()
        print(" -> PASSED!")

        print("[TEST 15] Testing Phase 3 S-Number Region Mapping...")
        test_s_number_mapping()
        print(" -> PASSED!")

        print("[TEST 16] Testing Phase 3 Exact ROI Bounds & Extraction Accuracy...")
        test_roi_accuracy()
        print(" -> PASSED!")

        print("[TEST 17] Testing Phase 3 Segment Enlargement View...")
        test_segment_enlargement()
        print(" -> PASSED!")

        print("[TEST 18] Testing Phase 3 Enter/Exit Segment View State Preservation...")
        test_enter_exit_segment_view()
        print(" -> PASSED!")

        print("[TEST 19] Testing Phase 3 Live Camera Segment Inspection Update...")
        test_camera_updating_live_segment()
        print(" -> PASSED!")

        print("[TEST 20] Testing Phase 3 Non-Destructive Frame State Guarantee...")
        test_non_destructive_frame_state()
        print(" -> PASSED!")

        print("[TEST 21] Testing Custom ROI Selection & Bounds Extraction...")
        test_custom_roi_selection_and_extraction()
        print(" -> PASSED!")

        # Phase 4 Tests
        print("[TEST 21] Testing Phase 4 Brightness Filter...")
        test_brightness_filter()
        print(" -> PASSED!")

        print("[TEST 22] Testing Phase 4 Contrast Filter...")
        test_contrast_filter()
        print(" -> PASSED!")

        print("[TEST 23] Testing Phase 4 Grayscale Filter...")
        test_grayscale_filter()
        print(" -> PASSED!")

        print("[TEST 24] Testing Phase 4 Gaussian Blur Filter...")
        test_blur_filter()
        print(" -> PASSED!")

        print("[TEST 25] Testing Phase 4 Sharpen Filter...")
        test_sharpen_filter()
        print(" -> PASSED!")

        print("[TEST 26] Testing Phase 4 Canny Edge Detection Filter...")
        test_edge_detection_filter()
        print(" -> PASSED!")

        print("[TEST 27] Testing Phase 4 CLAHE Filter...")
        test_clahe_filter()
        print(" -> PASSED!")

        print("[TEST 28] Testing Phase 4 Filter Pipeline & Non-Destructive Reset...")
        test_controller_filter_pipeline_and_non_destructive()
        print(" -> PASSED!")

        print("[TEST 29] Testing Phase 4 Video Loading & Seeking...")
        test_video_manager_loading_and_seeking()
        print(" -> PASSED!")

        print("[TEST 30] Testing Phase 4 Video Segment Inspection & Seeking...")
        test_app_controller_video_pipeline()
        print(" -> PASSED!")

        print("[TEST 31] Testing Phase 4 Video Recorder Start/Stop...")
        test_video_recorder_start_stop()
        print(" -> PASSED!")

        print("[TEST 32] Testing Phase 4 AppController Camera Recording Workflow...")
        test_app_controller_recording_workflow()
        print(" -> PASSED!")

        # Phase 5 Metrics Tests
        print("[TEST 33] Testing Phase 5 Brightness Calculation...")
        test_brightness_calculation()
        print(" -> PASSED!")

        print("[TEST 34] Testing Phase 5 Contrast Calculation...")
        test_contrast_calculation()
        print(" -> PASSED!")

        print("[TEST 35] Testing Phase 5 Sharpness Calculation...")
        test_sharpness_calculation()
        print(" -> PASSED!")

        print("[TEST 36] Testing Phase 5 Noise Calculation...")
        test_noise_calculation()
        print(" -> PASSED!")

        print("[TEST 37] Testing Phase 5 Exposure Calculation...")
        test_exposure_calculation()
        print(" -> PASSED!")

        print("[TEST 38] Testing Phase 5 Uniformity Calculation...")
        test_uniformity_calculation()
        print(" -> PASSED!")

        print("[TEST 39] Testing Phase 5 Whole Image & Per-Segment Quality Analysis...")
        test_whole_image_and_per_segment_analysis()
        print(" -> PASSED!")

        print("[TEST 40] Testing Phase 5 AppController Quality Analysis & Non-Destructive Guarantee...")
        test_app_controller_quality_analysis_non_destructive()
        print(" -> PASSED!")

        print("[TEST 41] Testing Phase 5 Video Seeking & Quality Analysis Update...")
        test_video_and_seeking_quality_analysis()
        print(" -> PASSED!")

        # Phase 5 Enhancement Tests
        print("[TEST 42] Testing Phase 5 Brightness Enhancement...")
        test_1_brightness_enhancement()
        print(" -> PASSED!")

        print("[TEST 43] Testing Phase 5 Contrast Enhancement...")
        test_2_contrast_enhancement()
        print(" -> PASSED!")

        print("[TEST 44] Testing Phase 5 Gamma Correction...")
        test_3_gamma_correction()
        print(" -> PASSED!")

        print("[TEST 45] Testing Phase 5 Denoising (Bilateral & Median)...")
        test_4_denoising()
        print(" -> PASSED!")

        print("[TEST 46] Testing Phase 5 Unsharp Mask Sharpening...")
        test_5_unsharp_mask_sharpening()
        print(" -> PASSED!")

        print("[TEST 47] Testing Phase 5 CLAHE Enhancement...")
        test_6_clahe_enhancement()
        print(" -> PASSED!")

        print("[TEST 48] Testing Phase 5 Auto Exposure Correction...")
        test_7_auto_exposure_correction()
        print(" -> PASSED!")

        print("[TEST 49] Testing Phase 5 Image Upscaling...")
        test_8_image_upscaling()
        print(" -> PASSED!")

        print("[TEST 50] Testing Phase 5 Research Preset (Low-Quality Webcam)...")
        test_9_research_preset_webcam()
        print(" -> PASSED!")

        print("[TEST 51] Testing Phase 5 Original Frame Preservation...")
        test_10_original_frame_preservation()
        print(" -> PASSED!")

        print("[TEST 52] Testing Phase 5 Processed Frame Generation...")
        test_11_processed_frame_generation()
        print(" -> PASSED!")

        print("[TEST 53] Testing Phase 5 Reset Enhancement...")
        test_12_reset_enhancement()
        print(" -> PASSED!")

        print("[TEST 54] Testing Phase 5 Before/After Comparison State...")
        test_13_before_after_comparison_state()
        print(" -> PASSED!")

        print("[TEST 55] Testing Phase 5 Live Camera Enhancement Pipeline...")
        test_14_live_camera_enhancement_pipeline()
        print(" -> PASSED!")

        print("[TEST 56] Testing Phase 5 Uploaded Video Enhancement...")
        test_15_uploaded_video_enhancement()
        print(" -> PASSED!")

        print("[TEST 57] Testing Phase 5 Paused Video Enhancement...")
        test_16_paused_video_enhancement()
        print(" -> PASSED!")

        print("[TEST 58] Testing Phase 5 Seeking Timeline Enhancement...")
        test_17_seeking_timeline_enhancement()
        print(" -> PASSED!")

        print("[TEST 59] Testing Phase 5 Segment-Level Enhancement...")
        test_18_segment_enhancement()
        print(" -> PASSED!")

        print("[TEST 60] Testing Phase 5 Segment ROI Accuracy...")
        test_19_segment_roi_accuracy()
        print(" -> PASSED!")

        print("[TEST 61] Testing Phase 5 Segment Full View Enhancement...")
        test_20_segment_full_view_enhancement()
        print(" -> PASSED!")

        print("[TEST 62] Testing Phase 5 Quality Metrics Before Enhancement...")
        test_21_quality_metrics_before_enhancement()
        print(" -> PASSED!")

        print("[TEST 63] Testing Phase 5 Quality Metrics After Enhancement...")
        test_22_quality_metrics_after_enhancement()
        print(" -> PASSED!")

        print("[TEST 64] Testing Phase 5 Non-Destructive Architecture Guarantee...")
        test_23_non_destructive_architecture_guarantee()
        print(" -> PASSED!")

        print("[TEST 65] Testing Phase 5 Application Startup...")
        test_24_application_startup()
        print(" -> PASSED!")

        # Phase 6 Quality Heatmaps Tests
        print("[TEST 66] Testing Phase 6 Heatmap Generation (Brightness)...")
        test_1_heatmap_generation_brightness()
        print(" -> PASSED!")

        print("[TEST 67] Testing Phase 6 Heatmap Generation (Contrast)...")
        test_2_heatmap_generation_contrast()
        print(" -> PASSED!")

        print("[TEST 68] Testing Phase 6 Heatmap Generation (Sharpness)...")
        test_3_heatmap_generation_sharpness()
        print(" -> PASSED!")

        print("[TEST 69] Testing Phase 6 Heatmap Generation (Noise)...")
        test_4_heatmap_generation_noise()
        print(" -> PASSED!")

        print("[TEST 70] Testing Phase 6 Heatmap Generation (Exposure)...")
        test_5_heatmap_generation_exposure()
        print(" -> PASSED!")

        print("[TEST 71] Testing Phase 6 Heatmap Generation (Uniformity)...")
        test_6_heatmap_generation_uniformity()
        print(" -> PASSED!")

        print("[TEST 72] Testing Phase 6 Colormap Palettes (Jet, Viridis, Hot, HSV)...")
        test_7_colormap_palettes()
        print(" -> PASSED!")

        print("[TEST 73] Testing Phase 6 Grid Presets (2x2, 3x3, 4x4) & Custom Grids...")
        test_8_grid_presets_and_custom_grids()
        print(" -> PASSED!")

        print("[TEST 74] Testing Phase 6 Non-Destructive Overlay Guarantee...")
        test_9_non_destructive_overlay_guarantee()
        print(" -> PASSED!")

        print("[TEST 75] Testing Phase 6 Live Camera Heatmap Update...")
        test_10_live_camera_heatmap_update()
        print(" -> PASSED!")

        print("[TEST 76] Testing Phase 6 Video Playback Heatmap...")
        test_11_video_playback_heatmap()
        print(" -> PASSED!")

        print("[TEST 77] Testing Phase 6 Paused Video Heatmap...")
        test_12_paused_video_heatmap()
        print(" -> PASSED!")

        print("[TEST 78] Testing Phase 6 Video Seeking Heatmap Recalculation...")
        test_13_video_seeking_heatmap_recalculation()
        print(" -> PASSED!")

        print("[TEST 79] Testing Phase 6 Segment Selection (S5) Compatibility...")
        test_14_segment_selection_compatibility()
        print(" -> PASSED!")

        print("[TEST 80] Testing Phase 6 Segment Full View Heatmap Accuracy...")
        test_15_segment_full_view_heatmap_accuracy()
        print(" -> PASSED!")

        print("[TEST 81] Testing Phase 6 Metric Quality Classification (GOOD/MODERATE/POOR)...")
        test_16_metric_classification_badges()
        print(" -> PASSED!")

        print("[TEST 82] Testing Toolbar Cleanup (Standalone Uniformity button removed)...")
        test_17_toolbar_cleanup_uniformity_button_removed()
        print(" -> PASSED!")

        # Phase 7 Object Detection Tests
        print("[TEST 83] Testing Phase 7 Detector Initialization & Status...")
        test_1_detector_initialization_and_status()
        print(" -> PASSED!")

        print("[TEST 84] Testing Phase 7 Detector Output Structure...")
        test_2_detector_output_structure()
        print(" -> PASSED!")

        print("[TEST 85] Testing Phase 7 Confidence Threshold Filtering...")
        test_3_confidence_threshold_filtering()
        print(" -> PASSED!")

        print("[TEST 86] Testing Phase 7 Static Image Object Detection...")
        test_4_static_image_detection()
        print(" -> PASSED!")

        print("[TEST 87] Testing Phase 7 Live Camera Object Detection...")
        test_5_live_camera_detection()
        print(" -> PASSED!")

        print("[TEST 88] Testing Phase 7 Video Playback Object Detection...")
        test_6_video_playback_detection()
        print(" -> PASSED!")

        print("[TEST 89] Testing Phase 7 Paused Video Object Detection...")
        test_7_paused_video_detection()
        print(" -> PASSED!")

        print("[TEST 90] Testing Phase 7 Video Seeking Object Detection Recalculation...")
        test_8_video_seeking_detection_recalculation()
        print(" -> PASSED!")

        print("[TEST 91] Testing Phase 7 Grid Compatibility & Spatial Mapping...")
        test_9_grid_compatibility_mapping()
        print(" -> PASSED!")

        print("[TEST 92] Testing Phase 7 Selected Cell ROI Object Attribution...")
        test_10_selected_cell_roi_object_attribution()
        print(" -> PASSED!")

        print("[TEST 93] Testing Phase 7 Segment Full View Object Detection...")
        test_11_segment_full_view_detection()
        print(" -> PASSED!")

        print("[TEST 94] Testing Phase 7 Mirror Camera Coordinate Handling...")
        test_12_mirror_camera_coordinate_handling()
        print(" -> PASSED!")

        print("[TEST 95] Testing Phase 7 Non-Destructive Architecture Guarantee...")
        test_13_non_destructive_architecture_guarantee()
        print(" -> PASSED!")

        print("[TEST 96] Testing Phase 7 Heatmap & Object Detection Coexistence...")
        test_14_heatmap_and_detection_coexistence()
        print(" -> PASSED!")

        print("[TEST 97] Testing Phase 7 Controller Integration & Signals...")
        test_15_controller_integration_signals()
        print(" -> PASSED!")

        print("[TEST 98] Testing Phase 7 Fallback Detector Error Handling...")
        test_16_fallback_detector_error_handling()
        print(" -> PASSED!")

        print("[TEST 99] Testing Phase 7 Clear Detections Pipeline...")
        test_17_clear_detections_pipeline()
        print(" -> PASSED!")

        print("[TEST 100] Testing Objects Button Enabled Status...")
        test_18_objects_button_enabled()
        print(" -> PASSED!")

        print("[TEST 101] Testing Objects Click Opens Sub-toolbar Panel...")
        test_19_objects_click_shows_panel()
        print(" -> PASSED!")

        print("[TEST 102] Testing Fallback Detector Produces Visible Detections...")
        test_20_fallback_detector_produces_visible_detections()
        print(" -> PASSED!")

        print("[TEST 103] Testing Rendering Overlay Draws Bounding Boxes...")
        test_21_rendering_overlay_draws_bounding_boxes()
        print(" -> PASSED!")

        print("[TEST 104] Testing Sidebar Detection Metrics Update...")
        test_22_sidebar_detection_metrics_update()
        print(" -> PASSED!")

        print("=" * 60)
        print("SUCCESS: ALL PHASE 1, 2, 3, 4, 5, 6 & 7 TESTS PASSED CLEANLY (104/104 PASSED)!")
        print("=" * 60)



        return 0
    except Exception as e:
        print(f"\n[FAILURE] Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(run_all_tests())
