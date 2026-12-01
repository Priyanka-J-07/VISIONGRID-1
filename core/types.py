"""Dataclasses and type definitions for VisionGrid."""

from dataclasses import dataclass
from typing import Optional, Tuple
import numpy as np


@dataclass
class ImageDimensions:
    width: int
    height: int
    channels: int

    @property
    def aspect_ratio(self) -> float:
        return self.width / self.height if self.height > 0 else 1.0


@dataclass
class GridConfig:
    rows: int = 3
    cols: int = 3
    visible: bool = False


@dataclass
class RegionInfo:
    label: str
    x: int
    y: int
    width: int
    height: int
