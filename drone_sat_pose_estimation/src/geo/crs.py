"""Coordinate reference system utilities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np
from pyproj import CRS, Transformer


@dataclass(slots=True)
class LocalFrame:
    geodetic: CRS
    projected: CRS
    transformer_to_proj: Transformer
    transformer_to_geo: Transformer
    origin_lla: Tuple[float, float, float]

    @classmethod
    def from_epsg(cls, geodetic_epsg: int, projected_epsg: int, origin_lla: Tuple[float, float, float]) -> "LocalFrame":
        geodetic = CRS.from_epsg(geodetic_epsg)
        projected = CRS.from_epsg(projected_epsg)
        transformer_to_proj = Transformer.from_crs(geodetic, projected, always_xy=True)
        transformer_to_geo = Transformer.from_crs(projected, geodetic, always_xy=True)
        return cls(geodetic, projected, transformer_to_proj, transformer_to_geo, origin_lla)

    def lla_to_utm(self, lon: float, lat: float, alt: float) -> Tuple[float, float, float]:
        x, y = self.transformer_to_proj.transform(lon, lat)
        return x, y, alt

    def utm_to_lla(self, x: float, y: float, z: float) -> Tuple[float, float, float]:
        lon, lat = self.transformer_to_geo.transform(x, y)
        return lon, lat, z

    def lla_to_local_enu(self, lon: float, lat: float, alt: float) -> Tuple[float, float, float]:
        x, y, z = self.lla_to_utm(lon, lat, alt)
        ox, oy, oz = self.lla_to_utm(*self.origin_lla)
        return x - ox, y - oy, z - oz

    def local_enu_to_lla(self, x: float, y: float, z: float) -> Tuple[float, float, float]:
        ox, oy, oz = self.lla_to_utm(*self.origin_lla)
        return self.utm_to_lla(x + ox, y + oy, z + oz)


def round_trip_test(frame: LocalFrame, lon: float, lat: float, alt: float) -> float:
    ex, ey, ez = frame.lla_to_local_enu(lon, lat, alt)
    lon2, lat2, alt2 = frame.local_enu_to_lla(ex, ey, ez)
    return float(np.linalg.norm([lon - lon2, lat - lat2, alt - alt2]))


__all__ = ["LocalFrame", "round_trip_test"]
