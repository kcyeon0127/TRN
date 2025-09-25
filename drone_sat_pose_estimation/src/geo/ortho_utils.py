"""Operations for sampling orthorectified imagery and DEM elevations."""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

import numpy as np
import rasterio
from rasterio.windows import Window


def sample_patch(path: str | Path, center_xy: Tuple[float, float], size_px: int) -> np.ndarray:
    """Extract a square patch centered at projected coordinates."""
    with rasterio.open(path) as src:
        col, row = src.index(*center_xy)
        half = size_px // 2
        window = Window(col - half, row - half, size_px, size_px)
        patch = src.read(window=window)
        return patch


def lookup_elevation(dem_path: str | Path, xy: Tuple[float, float]) -> float:
    with rasterio.open(dem_path) as dem:
        col, row = dem.index(*xy)
        band = dem.read(1)
        if row < 0 or col < 0 or row >= band.shape[0] or col >= band.shape[1]:
            return float("nan")
        elevation = band[row, col]
        return float(elevation)


__all__ = ["sample_patch", "lookup_elevation"]
