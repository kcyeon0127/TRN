"""Vector feature extraction helpers."""

from __future__ import annotations

from typing import Iterable

import geopandas as gpd
from shapely.geometry import LineString, Polygon


def filter_by_bounds(gdf: gpd.GeoDataFrame, bounds: Iterable[float]) -> gpd.GeoDataFrame:
    return gdf.cx[bounds[0] : bounds[2], bounds[1] : bounds[3]]


def extract_road_centerlines(gdf: gpd.GeoDataFrame) -> gpd.GeoSeries:
    return gdf[gdf.geometry.type.isin(["LineString", "MultiLineString"])].geometry


def extract_building_footprints(gdf: gpd.GeoDataFrame) -> gpd.GeoSeries:
    return gdf[gdf.geometry.type.isin(["Polygon", "MultiPolygon"])].geometry


__all__ = ["filter_by_bounds", "extract_road_centerlines", "extract_building_footprints"]
