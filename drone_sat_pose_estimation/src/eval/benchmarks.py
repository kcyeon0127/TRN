"""Benchmark helpers for running predefined scenarios."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List

from src.eval.metrics import TrajectoryMetrics


@dataclass(slots=True)
class BenchmarkScenario:
    name: str
    trajectory_path: Path
    ground_truth_path: Path

    def run(self) -> Dict[str, float]:
        metrics = TrajectoryMetrics.from_geojson(self.trajectory_path, self.ground_truth_path)
        return metrics.errors


def run_benchmarks(scenarios: List[BenchmarkScenario]) -> Dict[str, Dict[str, float]]:
    return {scenario.name: scenario.run() for scenario in scenarios}


__all__ = ["BenchmarkScenario", "run_benchmarks"]
