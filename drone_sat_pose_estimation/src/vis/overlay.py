"""Overlay estimated trajectories on orthophotos."""

from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import rasterio
from rasterio.plot import show as show_raster


def plot_on_map(traj_path: Path, ortho_path: Path | None, out_path: Path) -> None:
    traj = gpd.read_file(traj_path)
    fig, ax = plt.subplots(figsize=(8, 8))
    if ortho_path:
        with rasterio.open(ortho_path) as src:
            show_raster(src, ax=ax, alpha=0.7)
    traj.plot(ax=ax, color="red", linewidth=2)
    ax.set_title("Drone Trajectory")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)


__all__ = ["plot_on_map"]
