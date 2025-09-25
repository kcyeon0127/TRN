#!/usr/bin/env python
"""Evaluate estimated trajectories against ground truth."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.eval.metrics import TrajectoryMetrics


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--traj", type=Path, required=True, help="Estimated trajectory GeoJSON.")
    parser.add_argument("--gt", type=Path, required=True, help="Ground truth trajectory GeoJSON.")
    parser.add_argument("--out", type=Path, default=Path("outputs/reports/metrics.json"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    metrics = TrajectoryMetrics.from_geojson(args.traj, args.gt)
    report = metrics.summary()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(report)
    print(report)


if __name__ == "__main__":
    main()
