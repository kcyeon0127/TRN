#!/usr/bin/env python
"""Run factor-graph optimization (e.g., via GTSAM) using available measurements."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.fusion.factor_graph import FactorGraphSolver
from src.utils.logging import configure_logging
from src.utils.registry import ConfigRegistry


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfg", type=Path, default=Path("configs/fusion_factor_graph.yaml"))
    parser.add_argument("--dataset", type=Path, default=Path("configs/dataset_local.yaml"))
    parser.add_argument("--out", type=Path, required=True, help="Output optimized trajectory GeoJSON.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    configure_logging()

    solver = FactorGraphSolver(
        backend_cfg=ConfigRegistry.from_yaml(args.cfg),
        dataset_cfg=ConfigRegistry.from_yaml(args.dataset),
    )
    result = solver.optimize()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    solver.save_geojson(result, args.out)
    print(f"[factor-graph] Saved optimized trajectory to {args.out}")


if __name__ == "__main__":
    main()
