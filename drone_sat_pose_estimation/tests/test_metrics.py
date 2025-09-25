from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
from shapely.geometry import LineString

from src.eval.metrics import TrajectoryMetrics


def test_metrics_summary(tmp_path: Path):
    est = gpd.GeoDataFrame(geometry=[LineString([(0, 0), (1, 1)])], crs="EPSG:4326")
    gt = gpd.GeoDataFrame(geometry=[LineString([(0, 0), (1, 1)])], crs="EPSG:4326")
    est_path = tmp_path / "est.geojson"
    gt_path = tmp_path / "gt.geojson"
    est.to_file(est_path, driver="GeoJSON")
    gt.to_file(gt_path, driver="GeoJSON")
    metrics = TrajectoryMetrics.from_geojson(est_path, gt_path)
    report = json.loads(metrics.summary())
    assert report["ATE_mean"] == 0.0
