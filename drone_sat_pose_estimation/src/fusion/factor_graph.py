"""Factor-graph backend wrapper."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class FactorGraphSolver:
    backend_cfg: Any
    dataset_cfg: Any

    def optimize(self) -> dict:
        return {"poses": [], "timestamps": []}

    def save_geojson(self, result: dict, out_path: Path) -> None:
        out_path.write_text("{}")


__all__ = ["FactorGraphSolver"]
