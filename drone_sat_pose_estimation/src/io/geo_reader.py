"""Geospatial readers for raster and vector formats."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import geopandas as gpd
import rasterio


def open_raster(path: str | Path) -> rasterio.io.DatasetReader:
    return rasterio.open(Path(path))


def read_raster_array(path: str | Path) -> tuple[Any, rasterio.Affine, Dict[str, Any]]:
    with rasterio.open(path) as src:
        array = src.read()
        transform = src.transform
        meta = src.meta.copy()
    return array, transform, meta


def read_vector(path: str | Path) -> gpd.GeoDataFrame:
    return gpd.read_file(Path(path))


__all__ = ["open_raster", "read_raster_array", "read_vector"]
