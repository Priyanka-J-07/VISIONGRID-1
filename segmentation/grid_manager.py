"""Spatial Grid Segmentation Engine for VisionGrid.
Divides image frame into non-overlapping spatial regions (S1, S2, S3, ..., Sn).
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional
import cv2
import numpy as np


@dataclass
class GridCell:
    """Represents a single non-overlapping spatial grid cell region."""
    cell_id: str  # e.g., "S1", "S2"
    row: int      # 0-indexed row
    col: int      # 0-indexed column
    x_min: int    # Left pixel boundary
    y_min: int    # Top pixel boundary
    x_max: int    # Right pixel boundary
    y_max: int    # Bottom pixel boundary

    @property
    def width(self) -> int:
        return self.x_max - self.x_min

    @property
    def height(self) -> int:
        return self.y_max - self.y_min

    @property
    def center(self) -> Tuple[int, int]:
        return (self.x_min + self.width // 2, self.y_min + self.height // 2)


@dataclass
class GridConfig:
    """Configuration state for spatial grid segmentation."""
    rows: int = 3
    cols: int = 3
    visible: bool = False
    preset_name: str = "3x3"
    line_color: Tuple[int, int, int] = (248, 189, 56)  # Sky blue RGB (BGR for OpenCV: (56, 189, 248))
    label_color: Tuple[int, int, int] = (255, 255, 255) # White
    line_thickness: int = 2
    selected_cell_id: Optional[str] = None  # Currently clicked/selected spatial cell ID (e.g. "S5")


class GridManager:
    """Manages spatial grid partitioning, cell calculations, and non-destructive overlay rendering."""

    def __init__(self, rows: int = 3, cols: int = 3):
        self.config = GridConfig(rows=rows, cols=cols, visible=False, preset_name=f"{rows}x{cols}")

    def set_preset(self, preset: str):
        """Sets grid size by preset string ("2x2", "3x3", "4x4")."""
        if preset == "2x2":
            self.config.rows = 2
            self.config.cols = 2
            self.config.preset_name = "2x2"
        elif preset == "3x3":
            self.config.rows = 3
            self.config.cols = 3
            self.config.preset_name = "3x3"
        elif preset == "4x4":
            self.config.rows = 4
            self.config.cols = 4
            self.config.preset_name = "4x4"
        else:
            raise ValueError(f"Unknown preset: {preset}")
        self.config.selected_cell_id = None

    def set_custom(self, rows: int, cols: int):
        """Sets custom grid dimensions."""
        if rows < 1 or cols < 1:
            raise ValueError("Rows and columns must be at least 1")
        self.config.rows = rows
        self.config.cols = cols
        self.config.preset_name = f"Custom ({rows}x{cols})"
        self.config.selected_cell_id = None

    def show_grid(self):
        self.config.visible = True

    def hide_grid(self):
        self.config.visible = False

    def toggle_grid(self) -> bool:
        self.config.visible = not self.config.visible
        return self.config.visible

    def clear_grid(self):
        self.config.visible = False
        self.config.selected_cell_id = None

    def select_cell_by_id(self, cell_id: Optional[str]):
        """Sets selected cell by ID string (e.g. 'S5' or None to clear)."""
        self.config.selected_cell_id = cell_id

    def select_cell_at_pos(self, x: int, y: int, width: int, height: int) -> Optional[GridCell]:
        """Finds and selects grid cell containing pixel coordinate (x, y)."""
        if width <= 0 or height <= 0:
            return None
        cells = self.calculate_cells(width, height)
        for cell in cells:
            if cell.x_min <= x < cell.x_max and cell.y_min <= y < cell.y_max:
                self.config.selected_cell_id = cell.cell_id
                return cell
        return None

    def get_selected_cell(self, width: int, height: int) -> Optional[GridCell]:
        """Returns GridCell dataclass for currently selected cell ID if available."""
        if not self.config.selected_cell_id or width <= 0 or height <= 0:
            return None
        return self.get_cell_by_id(self.config.selected_cell_id, width, height)

    def get_cell_by_id(self, cell_id: str, width: int, height: int) -> Optional[GridCell]:
        """Returns GridCell dataclass for a specific cell ID string (e.g., 'S1', 'S5')."""
        if not cell_id or width <= 0 or height <= 0:
            return None
        cells = self.calculate_cells(width, height)
        for cell in cells:
            if cell.cell_id == cell_id:
                return cell
        return None

    def extract_cell_roi(self, frame: np.ndarray, cell_id: Optional[str] = None) -> Optional[np.ndarray]:
        """Extracts a non-destructive cropped ROI view for a given cell ID or selected cell."""
        if frame is None or frame.size == 0:
            return None
        h, w = frame.shape[:2]
        target_id = cell_id or self.config.selected_cell_id
        if not target_id:
            return None
        cell = self.get_cell_by_id(target_id, w, h)
        if cell:
            return frame[cell.y_min:cell.y_max, cell.x_min:cell.x_max].copy()
        return None


    @property
    def is_visible(self) -> bool:
        return self.config.visible

    def calculate_cells(self, width: int, height: int) -> List[GridCell]:
        """Calculates spatial grid cells covering 100% of the image frame with zero gaps."""
        if width <= 0 or height <= 0:
            return []

        rows = self.config.rows
        cols = self.config.cols
        cells = []

        row_height = height / rows
        col_width = width / cols

        cell_index = 1
        for r in range(rows):
            y_min = int(round(r * row_height))
            y_max = int(round((r + 1) * row_height)) if r < rows - 1 else height

            for c in range(cols):
                x_min = int(round(c * col_width))
                x_max = int(round((c + 1) * col_width)) if c < cols - 1 else width

                cell = GridCell(
                    cell_id=f"S{cell_index}",
                    row=r,
                    col=c,
                    x_min=x_min,
                    y_min=y_min,
                    x_max=x_max,
                    y_max=y_max
                )
                cells.append(cell)
                cell_index += 1

        return cells

    def draw_overlay(self, frame: np.ndarray) -> np.ndarray:
        """Renders grid lines and S1, S2... labels onto a copy of the input frame."""
        if not self.config.visible or frame is None:
            return frame

        h, w = frame.shape[:2]
        cells = self.calculate_cells(w, h)
        if not cells:
            return frame

        overlay = frame.copy()
        color = self.config.line_color
        thickness = self.config.line_thickness

        # Draw grid lines & highlight selected segment
        for cell in cells:
            is_selected = (cell.cell_id == self.config.selected_cell_id)

            if is_selected:
                # Soft transparent highlight fill overlay for selected cell (Cyan-Teal tint)
                sub_region = overlay[cell.y_min:cell.y_max, cell.x_min:cell.x_max]
                highlight_color = np.array([212, 212, 45], dtype=np.uint8)  # Cyan-Teal BGR
                blended = cv2.addWeighted(sub_region, 0.80, np.full_like(sub_region, highlight_color), 0.20, 0)
                overlay[cell.y_min:cell.y_max, cell.x_min:cell.x_max] = blended

                # Draw thick prominent Cyan border for selected cell (no harsh yellow/orange)
                cv2.rectangle(overlay, (cell.x_min, cell.y_min), (cell.x_max - 1, cell.y_max - 1), (212, 212, 45), 3)
            else:
                # Standard sleek Sky Blue cell border
                cv2.rectangle(overlay, (cell.x_min, cell.y_min), (cell.x_max - 1, cell.y_max - 1), color, thickness)

            # Draw Label (e.g. S1, S2, S3...)
            label_text = f"{cell.cell_id} [SELECTED]" if is_selected else cell.cell_id
            
            # Determine font scale dynamically based on cell dimensions
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = max(0.4, min(cell.width, cell.height) / 160.0)
            text_thickness = max(1, int(font_scale * 2))

            text_size = cv2.getTextSize(label_text, font, font_scale, text_thickness)[0]
            
            # Position label in top-left corner of each cell with padding
            margin = 8
            tx = cell.x_min + margin
            ty = cell.y_min + text_size[1] + margin

            # Draw dark background badge for text readability
            bg_rect_min = (tx - 4, ty - text_size[1] - 4)
            bg_rect_max = (tx + text_size[0] + 4, ty + 4)
            badge_bg = (199, 132, 2) if is_selected else (15, 23, 42)  # Sky Blue for selected badge, dark slate otherwise
            badge_text_color = (255, 255, 255) if is_selected else self.config.label_color
            
            cv2.rectangle(overlay, bg_rect_min, bg_rect_max, badge_bg, -1)

            # Draw text
            cv2.putText(overlay, label_text, (tx, ty), font, font_scale, badge_text_color, text_thickness, cv2.LINE_AA)

        return overlay

