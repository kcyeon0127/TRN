"""Web map utilities (folium/kepler)."""

from __future__ import annotations

from pathlib import Path

import folium
import geopandas as gpd


def export_webmap(traj_path: Path, out_path: Path) -> None:
    traj = gpd.read_file(traj_path)
    center = traj.geometry.unary_union.centroid
    fmap = folium.Map(location=[center.y, center.x], zoom_start=15)
    for _, row in traj.iterrows():
        geom = row.geometry
        if geom.geom_type == "LineString":
            coords = [(lat, lon) for lon, lat, *_ in geom.coords]
            folium.PolyLine(coords, color="red", weight=3).add_to(fmap)
    fmap.save(out_path)


__all__ = ["export_webmap"]
