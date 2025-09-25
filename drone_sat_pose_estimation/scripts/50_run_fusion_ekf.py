#!/usr/bin/env python
"""Run EKF-based sensor fusion using telemetry, VO, and PnP measurements."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.fusion.ekf import AttitudePositionEKF
from src.fusion.measurement_models import VOUpdate, PnPUpdate, GNSSUpdate, AltitudeUpdate
from src.utils.logging import configure_logging
from src.utils.registry import ConfigRegistry


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tele", type=Path, required=True, help="Telemetry parquet file.")
    parser.add_argument("--vo", type=Path, help="VO npz/json file.")
    parser.add_argument("--pnp", type=Path, help="Directory with PnP results.")
    parser.add_argument("--cfg", type=Path, default=Path("configs/fusion_ekf.yaml"))
    parser.add_argument("--out", type=Path, required=True, help="Output trajectory GeoJSON.")
    return parser.parse_args()


def load_vo(path: Path) -> dict:
    if not path:
        return {}
    if path.suffix.lower() == ".json":
        import json

        return json.loads(path.read_text())
    data = np.load(path)
    return {k: data[k] for k in data.files}


def main() -> None:
    args = parse_args()
    configure_logging()

    config = ConfigRegistry.from_yaml(args.cfg)
    ekf = AttitudePositionEKF(config)

    tele = pd.read_parquet(args.tele)
    vo = load_vo(args.vo) if args.vo and args.vo.exists() else {}

    if args.pnp and args.pnp.exists():
        pnp_measurements = list(Path(args.pnp).glob("*.json"))
    else:
        pnp_measurements = []

    for _, row in tele.sort_values("timestamp").iterrows():
        ekf.predict(row)
        if vo:
            update = VOUpdate.from_row(row, vo)
            if update:
                ekf.update(update)
        if pnp_measurements:
            update = PnPUpdate.from_directory(row, pnp_measurements)
            if update:
                ekf.update(update)
        gnss_update = GNSSUpdate.from_row(row)
        ekf.update(gnss_update)
        if not np.isnan(row.get("alt_msl", np.nan)):
            ekf.update(AltitudeUpdate(row["alt_msl"]))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    ekf.save_geojson(args.out)
    print(f"[ekf] Trajectory saved to {args.out}")


if __name__ == "__main__":
    main()
