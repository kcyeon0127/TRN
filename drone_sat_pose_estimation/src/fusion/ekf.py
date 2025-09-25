"""Extended Kalman Filter for drone pose estimation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
from shapely.geometry import Point

from src.fusion.motion_models import constant_velocity
from src.io.writer import write_geojson


@dataclass(slots=True)
class EKFConfig:
    state_order: List[str]
    init_cov_diag: List[float]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EKFConfig":
        state = data["state"]
        return cls(state_order=state["order"], init_cov_diag=state["init_cov_diag"])


class AttitudePositionEKF:
    def __init__(self, config: Any) -> None:
        cfg = EKFConfig.from_dict(config.data if hasattr(config, "data") else config)
        self.state = np.zeros(len(cfg.state_order))
        self.cov = np.diag(cfg.init_cov_diag)
        self.state_order = cfg.state_order
        self.history: List[Dict[str, Any]] = []

    def predict(self, tele_row) -> None:
        dt = 0.01
        self.state = constant_velocity(self.state, dt)
        self.cov += np.eye(len(self.state)) * 0.01
        self.history.append({"timestamp": int(tele_row["timestamp"]), "state": self.state.copy()})

    def update(self, measurement) -> None:
        if measurement is None:
            return
        z, R = measurement.z, measurement.R
        H = np.zeros((len(z), len(self.state)))
        indices = [self.state_order.index(name) for name in measurement.state_names]
        for row_idx, state_idx in enumerate(indices):
            H[row_idx, state_idx] = 1.0
        state_subset = self.state[indices]
        y = z - state_subset
        S = H @ self.cov @ H.T + R
        K = self.cov @ H.T @ np.linalg.inv(S)
        self.state += (K @ y)
        self.cov = (np.eye(len(self.state)) - K @ H) @ self.cov

    def save_geojson(self, path: Path) -> None:
        features = []
        for entry in self.history:
            pt = Point(float(entry["state"][0]), float(entry["state"][1]), float(entry["state"][2]))
            features.append({"geometry": pt, "properties": {"timestamp": entry["timestamp"]}})
        write_geojson(features, path)


__all__ = ["AttitudePositionEKF"]
