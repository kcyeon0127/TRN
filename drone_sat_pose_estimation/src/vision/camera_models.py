"""Camera model definitions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np


@dataclass(slots=True)
class PinholeCamera:
    fx: float
    fy: float
    cx: float
    cy: float
    distortion: Tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)

    def K(self) -> np.ndarray:
        return np.array([[self.fx, 0.0, self.cx], [0.0, self.fy, self.cy], [0.0, 0.0, 1.0]])


__all__ = ["PinholeCamera"]
