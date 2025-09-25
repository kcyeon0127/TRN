"""Measurement model abstractions for EKF updates."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd


@dataclass(slots=True)
class Measurement:
    z: np.ndarray
    R: np.ndarray
    state_names: tuple[str, ...]


@dataclass(slots=True)
class VOUpdate(Measurement):
    @classmethod
    def from_row(cls, row: pd.Series, vo_data: dict) -> "VOUpdate | None":
        return None


@dataclass(slots=True)
class PnPUpdate(Measurement):
    @classmethod
    def from_directory(cls, row: pd.Series, pnp_files: list) -> "PnPUpdate | None":
        return None


@dataclass(slots=True)
class GNSSUpdate(Measurement):
    @classmethod
    def from_row(cls, row: pd.Series) -> "GNSSUpdate":
        meas = np.array([row.get("x_local"), row.get("y_local"), row.get("z_local", row.get("alt_msl"))])
        R = np.diag([4.0, 4.0, 9.0])
        return cls(meas, R, ("x", "y", "z"))


@dataclass(slots=True)
class AltitudeUpdate(Measurement):
    def __init__(self, altitude: float, variance: float = 4.0) -> None:
        super().__init__(np.array([altitude]), np.array([[variance]]), ("z",))


__all__ = ["Measurement", "VOUpdate", "PnPUpdate", "GNSSUpdate", "AltitudeUpdate"]
