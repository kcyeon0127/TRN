"""Output helpers for common geospatial products."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable

import geopandas as gpd
import numpy as np
import rasterio
from shapely.geometry import mapping


def write_geojson(obj: Any, path: str | Path) -> None:
    if isinstance(obj, gpd.GeoDataFrame):
        obj.to_file(path, driver="GeoJSON")
        return
    if isinstance(obj, Iterable):
        features = []
        for item in obj:
            geom = item.get("geometry")
            props = item.get("properties", {})
            features.append({"type": "Feature", "geometry": mapping(geom), "properties": props})
        payload = {"type": "FeatureCollection", "features": features}
        Path(path).write_text(json.dumps(payload, indent=2))
    else:
        Path(path).write_text(json.dumps(obj, indent=2))


def write_raster(array: np.ndarray, meta: Dict[str, Any], path: str | Path) -> None:
    meta = meta.copy()
    meta.update({"count": array.shape[0]})
    with rasterio.open(path, "w", **meta) as dst:
        dst.write(array)


def write_feature_collection(geoms: Iterable[tuple]) -> Dict[str, Any]:
    return {
        "type": "FeatureCollection",
        "features": [
            {"type": "Feature", "geometry": mapping(geom), "properties": props}
            for geom, props in geoms
        ],
    }


__all__ = ["write_geojson", "write_raster", "write_feature_collection"]
