"""Matplotlib-based trajectory plotting utilities."""

from __future__ import annotations

from pathlib import Path
from typing import List

import geopandas as gpd
import matplotlib.pyplot as plt


def plot_trajectories(paths: List[Path], labels: List[str], out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 6))
    for path, label in zip(paths, labels):
        traj = gpd.read_file(path)
        traj.plot(ax=ax, label=label)
    ax.legend()
    ax.set_title("Trajectory Comparison")
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)


__all__ = ["plot_trajectories"]
