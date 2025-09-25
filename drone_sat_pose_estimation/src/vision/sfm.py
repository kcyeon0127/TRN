"""Hooks for integrating SfM pipelines (e.g., COLMAP wrappers)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional


def run_sfm(frames_dir: Path, output_dir: Path, colmap_bin: Optional[Path] = None) -> Dict[str, Path]:
    """Placeholder for SfM integration."""
    output_dir.mkdir(parents=True, exist_ok=True)
    sparse_model = output_dir / "sparse"
    dense_model = output_dir / "dense"
    sparse_model.mkdir(exist_ok=True)
    dense_model.mkdir(exist_ok=True)
    return {"sparse": sparse_model, "dense": dense_model}


__all__ = ["run_sfm"]
