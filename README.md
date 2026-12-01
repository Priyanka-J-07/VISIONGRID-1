# VisionGrid

**VisionGrid: A User-Controlled Real-Time Image Segmentation, Image Processing, Image Uniformity, Object Detection, and Interactive ROI Inspection System**

VisionGrid is a Python desktop computer-vision application built with PySide6 and OpenCV. It operates on both live webcam feeds, uploaded static images, and video files, offering interactive spatial grid segmentation, ROI drawing/inspection, measurable quality uniformity analysis, non-destructive image filtering, heatmaps, and object detection.

---

## 🎯 Key Concepts

### Spatial Grid Segmentation & Custom ROI
- **Segment & ROI**: The core segmentation in VisionGrid divides the image canvas into fixed, non-overlapping spatial regions labelled **S1, S2, S3, ..., Sn** (e.g., 3x3 grid) or user-selected custom rectangular **Regions of Interest (ROI)** drawn directly on the display canvas.
- Spatial regions and custom ROIs allow focused quality analysis, metric comparison, and object detection attribution.

### Object Detection & Visual Overlay
- Object detection runs using YOLOv8 / Ultralytics (or graceful fallback) to identify object classes (e.g. person, laptop, bottle) and map them to their primary containing grid region (e.g., "Person inside S5").
- Bounding boxes are rendered in a sleek sky blue / cyan-teal color palette with dark slate label badges for high contrast and readability.
- **Motion Detection is NOT part of the current or planned VisionGrid scope.**

### Camera Orientation (Natural View) & Performance
- **Natural / Non-Mirrored Default**: Live camera feed defaults to non-mirrored view (left in physical scene is left on display).
- **Mirror Camera Control**: An optional `Mirror Camera` toggle button is provided in the control bar (`OFF` = Natural View, `ON` = Mirrored View).
- **Live Camera FPS**: Optimized thread capture delivers a smooth, low-latency 25–30 FPS live preview.

---

## 📁 Project Architecture

```
visiongrid/
├── main.py                     # Entry point
├── requirements.txt            # Package dependencies
├── README.md                   # System documentation
├── PROJECT_STATUS.md           # Progress tracking & system state
├── config/                     # Settings and styling theme JSON
├── ui/                         # User Interface components (PySide6)
│   ├── main_window.py          # Primary layout container
│   ├── image_canvas.py         # Custom canvas with aspect-ratio preservation & ROI mouse drawing
│   ├── controls_panel.py       # Broad navigation & action controls
│   ├── status_panel.py         # Organized 4-section metrics sidebar
│   └── dialogs.py              # User alerts and file selectors
├── core/                       # State & engine logic
│   ├── app_controller.py       # Orchestrator & ROI state controller
│   ├── camera_manager.py       # Threaded OpenCV camera pipeline (25-30 FPS)
│   ├── image_loader.py         # Image import and validation
│   ├── frame_state.py          # Original, processed, and display frame state container
│   ├── constants.py            # Global constants
│   └── types.py                # Type definitions
├── segmentation/               # Grid segmentation & ROI engine
├── processing/                 # Image filtering & object detector
├── analysis/                   # Metrics & heatmaps
├── data/                       # Dataset & log output
├── models/                     # Deep learning weights & inference engines
└── tests/                      # Automated test suite
```

---

## 🛠️ Installation & Setup

1. **Clone or open project directory**:
   ```bash
   cd RESEARCH-VISIONGRID
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Application**:
   ```bash
   python main.py
   ```

---

## 📊 Phase-by-Phase Roadmap

- [x] **Phase 1: Foundation & Full View** (GUI Shell, Natural Live Camera Feed, Mirror Toggle, Upload Image, Aspect Ratio Preservation, Resizable & Fullscreen Modes, Reset & Exit).
- [x] **Phase 2: Spatial Grid Segmentation** (2x2, 3x3, 4x4, Custom grid overlay, S1-Sn labeling, Show/Hide/Clear controls, interactive canvas segment selection).
- [x] **Phase 3: Custom ROI & Segment Selection** (Interactive ROI mouse drawing, precise S1-Sn region selection, ROI pixel accuracy, Segment Full View enlarged inspection, live camera feed support, non-destructive cropping).
- [x] **Phase 4: Image Processing & Video Workflow** (Brightness, contrast, grayscale, blur, sharpen, CLAHE, edge detection, live camera MP4 recording, video upload/playback/seeking, video grid segmentation).
- [x] **Phase 5: Image Uniformity & Quality Analysis** (Measurable per-region metrics: brightness, contrast, sharpness, noise, exposure, spatial uniformity, bilateral denoising, unsharp mask, gamma, auto-exposure, research presets & before/after view comparison).
- [x] **Phase 6: Spatial Quality Heatmaps** (Visual colormap overlays for Brightness, Contrast, Sharpness, Noise, Exposure, Uniformity across S1-Sn grid regions with Jet, Viridis, Hot, HSV palettes).
- [x] **Phase 7: Spatial Object Detection Engine** (Modular YOLO object detection mapped to spatial grid S1-Sn and ROI with confidence threshold slider, sleek bounding box overlays, mirror alignment, Segment Full View support & heatmap coexistence).
- [x] **Phase 8: Final UI Cleanup & Camera Performance** (Subtle grid line colors, broad legibility controls, organized 4-section right status panel, 25–30 FPS live camera optimization).
- [x] **Scope Clarification**: Motion Detection is explicitly NOT part of the current or planned VisionGrid scope.

---

## 🧪 Testing

Run test suite:
```bash
python tests/run_tests.py
```
Or with pytest:
```bash
pytest tests/
```
