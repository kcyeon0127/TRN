"""Alignment utilities between drone imagery and map layers."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import numpy as np

from src.geo.crs import LocalFrame
from src.vision.homography import estimate_homography


def align_frame_to_map(image_pts: np.ndarray, map_pts: np.ndarray) -> np.ndarray | None:
    H, mask = estimate_homography(image_pts, map_pts)
    return H if mask.sum() >= 4 else None


@dataclass(slots=True)
class AlignmentContext:
    frame: LocalFrame
    dem_path: Optional[Path]


__all__ = ["align_frame_to_map", "AlignmentContext"]
