"""State transition utilities for IMU-driven models."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np


def constant_velocity(state: np.ndarray, dt: float) -> np.ndarray:
    new_state = state.copy()
    new_state[0:3] += state[3:6] * dt
    return new_state


def integrate_imu(state: np.ndarray, accel: np.ndarray, gyro: np.ndarray, dt: float) -> np.ndarray:
    new_state = state.copy()
    new_state[3:6] += accel * dt
    new_state[0:3] += new_state[3:6] * dt
    new_state[6:9] += gyro * dt
    return new_state


@dataclass(slots=True)
class ProcessNoise:
    position: float
    velocity: float
    attitude: float

    def as_covariance(self) -> np.ndarray:
        return np.diag([
            self.position,
            self.position,
            self.position,
            self.velocity,
            self.velocity,
            self.velocity,
            self.attitude,
            self.attitude,
            self.attitude,
        ])


__all__ = ["constant_velocity", "integrate_imu", "ProcessNoise"]
