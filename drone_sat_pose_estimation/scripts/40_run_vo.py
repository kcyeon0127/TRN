#!/usr/bin/env python
"""Run a lightweight visual odometry baseline on extracted frames."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.vision.vo import run_visual_odometry


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames", type=Path, required=True, help="Directory with ordered frames.")
    parser.add_argument("--out", type=Path, required=True, help="Output NPZ or JSON file.")
    parser.add_argument("--camera", type=Path, default=Path("configs/camera_intrinsics.yaml"))
    parser.add_argument("--format", choices=["npz", "json"], default="npz")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    trajectory = run_visual_odometry(args.frames, args.camera)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.format == "json":
        args.out.write_text(json.dumps(trajectory, indent=2))
    else:
        import numpy as np

        np.savez(args.out, **trajectory)
    print(f"[vo] Saved trajectory to {args.out}")


if __name__ == "__main__":
    main()
