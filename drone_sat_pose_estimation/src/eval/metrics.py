"""Metrics for trajectory evaluation."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict

import geopandas as gpd
import numpy as np


@dataclass(slots=True)
class TrajectoryMetrics:
    errors: Dict[str, float]

    @classmethod
    def from_geojson(cls, est_path: Path, gt_path: Path) -> "TrajectoryMetrics":
        est = gpd.read_file(est_path)
        gt = gpd.read_file(gt_path)
        est = est.to_crs(gt.crs)
        dists = est.geometry.distance(gt.geometry)
        errors = {
            "ATE_mean": float(dists.mean()),
            "ATE_max": float(dists.max()),
            "ATE_rmse": float(np.sqrt((dists ** 2).mean())),
        }
        return cls(errors)

    def summary(self) -> str:
        return json.dumps(self.errors, indent=2)


__all__ = ["TrajectoryMetrics"]
