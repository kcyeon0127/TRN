"""Combine DEM and SAR intensity into a fused height surface."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import numpy as np
import rasterio


def fuse_dem_sar(dem_path: Path, sar_path: Path, out_path: Path, weight: float = 0.5) -> Dict[str, Path]:
    with rasterio.open(dem_path) as dem, rasterio.open(sar_path) as sar:
        dem_data = dem.read(1).astype(np.float32)
        sar_data = sar.read(1).astype(np.float32)
        fusion = (1 - weight) * dem_data + weight * sar_data
        profile = dem.profile
        profile.update(dtype="float32", count=1)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with rasterio.open(out_path, "w", **profile) as dst:
            dst.write(fusion, 1)
    return {"dem": dem_path, "sar": sar_path, "fusion": out_path}


__all__ = ["fuse_dem_sar"]
