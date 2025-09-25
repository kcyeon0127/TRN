#!/usr/bin/env python
"""Visualize trajectories and overlays against the orthophoto."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.vis.overlay import plot_on_map
from src.vis.webmap import export_webmap


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--traj", type=Path, required=True, help="Trajectory GeoJSON.")
    parser.add_argument("--ortho", type=Path, help="Orthophoto raster.")
    parser.add_argument("--out", type=Path, default=Path("outputs/plots/trajectory.png"))
    parser.add_argument("--webmap", type=Path, help="Optional web map HTML output.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    plot_on_map(args.traj, args.ortho, args.out)
    if args.webmap:
        args.webmap.parent.mkdir(parents=True, exist_ok=True)
        export_webmap(args.traj, args.webmap)
        print(f"[viz] Exported web map to {args.webmap}")
    print(f"[viz] Saved overlay plot to {args.out}")


if __name__ == "__main__":
    main()
