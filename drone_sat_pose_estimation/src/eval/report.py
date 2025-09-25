"""Reporting utilities for evaluation results."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt


def write_metrics_table(metrics: Dict[str, Dict[str, float]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(metrics, indent=2))


def plot_error_curves(errors: Dict[str, float], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots()
    ax.bar(list(errors.keys()), list(errors.values()))
    ax.set_ylabel("Error")
    ax.set_title("Trajectory Metrics")
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


__all__ = ["write_metrics_table", "plot_error_curves"]
