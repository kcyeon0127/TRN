"""Homography estimation wrappers."""

from __future__ import annotations

from typing import Tuple

import cv2
import numpy as np


def estimate_homography(src_pts: np.ndarray, dst_pts: np.ndarray) -> Tuple[np.ndarray | None, np.ndarray]:
    if len(src_pts) < 4:
        return None, np.array([])
    H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
    if mask is None:
        mask = np.zeros(len(src_pts), dtype=bool)
    return H, mask.ravel().astype(bool)


__all__ = ["estimate_homography"]
