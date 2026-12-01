"""Global constants for VisionGrid application."""

APP_NAME = "VisionGrid"
APP_VERSION = "1.0.0"

# Input Modes
MODE_FULL_VIEW = "FULL_VIEW"
MODE_GRID_SEGMENTATION = "GRID_SEGMENTATION"
MODE_DRAW_ROI = "DRAW_ROI"
MODE_PROCESSING = "PROCESSING"
MODE_UNIFORMITY = "UNIFORMITY"
MODE_OBJECTS = "OBJECTS"

# Source Types
SOURCE_NONE = "NONE"
SOURCE_CAMERA = "CAMERA"
SOURCE_IMAGE = "IMAGE"
SOURCE_VIDEO = "VIDEO"

# Supported Formats
SUPPORTED_IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".bmp", ".webp"]
SUPPORTED_VIDEO_EXTENSIONS = [".mp4", ".avi", ".mov", ".mkv", ".webm"]

# Filter Types (Phase 4)
FILTER_NONE = "None"
FILTER_BRIGHTNESS = "Brightness"
FILTER_CONTRAST = "Contrast"
FILTER_GRAYSCALE = "Grayscale"
FILTER_BLUR = "Blur"
FILTER_SHARPEN = "Sharpen"
FILTER_EDGE = "Edge Detection"
FILTER_CLAHE = "CLAHE"
FILTER_DENOISE = "Bilateral Denoise"
FILTER_GAMMA = "Gamma Correction"
FILTER_AUTO_EXPOSURE = "Auto Exposure"
FILTER_WHITE_BALANCE = "Auto White Balance"
FILTER_UPSCALE = "High-Quality Upscaling"

# Enhancement Presets (Phase 5)
PRESET_ORIGINAL = "Original"
PRESET_WEBCAM = "Low-Quality Webcam"
PRESET_LOW_LIGHT = "Low-Light Enhancement"
PRESET_DETAIL = "Detail Enhancement"
PRESET_NOISE_REDUCTION = "Noise Reduction"
PRESET_HIGH_CONTRAST = "High Contrast"
PRESET_CUSTOM = "Custom"

# Comparison View Modes (Phase 5)
VIEW_ENHANCED = "ENHANCED"
VIEW_ORIGINAL = "ORIGINAL"

# Quality Heatmaps (Phase 6)
HEATMAP_BRIGHTNESS = "Brightness"
HEATMAP_CONTRAST = "Contrast"
HEATMAP_SHARPNESS = "Sharpness"
HEATMAP_NOISE = "Noise"
HEATMAP_EXPOSURE = "Exposure"
HEATMAP_UNIFORMITY = "Uniformity"

COLORMAP_JET = "Jet (Thermal)"
COLORMAP_VIRIDIS = "Viridis"
COLORMAP_HOT = "Hot"
COLORMAP_HSV = "HSV"

# Object Detection (Phase 7)
DETECTION_DEFAULT_CONF = 0.40
DETECTION_MIN_CONF = 0.25
DETECTION_MAX_CONF = 0.90




