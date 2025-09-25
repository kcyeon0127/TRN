"""PnP pose estimation helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

import cv2
import numpy as np

from src.geo.ortho_utils import lookup_elevation
from src.utils.registry import ConfigRegistry


def build_camera_matrix(camera_cfg: ConfigRegistry | Dict[str, float]) -> np.ndarray:
    if isinstance(camera_cfg, ConfigRegistry):
        intr = camera_cfg["intrinsics"]
    else:
        intr = camera_cfg
    fx, fy, cx, cy = intr["fx"], intr["fy"], intr["cx"], intr["cy"]
    return np.array([[fx, 0, cx], [0, fy, cy], [0, 0, 1]], dtype=np.float64)


def estimate_pose_pnp(
    image_points: np.ndarray,
    map_points: np.ndarray,
    dem_path: Optional[Path],
    camera_cfg: Optional[ConfigRegistry | Dict[str, float]] = None,
) -> Dict[str, list] | None:
    if image_points.shape[0] < 4:
        return None
    if dem_path and dem_path.exists():
        z = np.array([lookup_elevation(dem_path, tuple(pt)) for pt in map_points], dtype=np.float32)
    else:
        z = np.zeros(len(map_points), dtype=np.float32)
    object_points = np.column_stack([map_points, z])
    valid_mask = ~np.isnan(object_points).any(axis=1)
    object_points = object_points[valid_mask].astype(np.float32)
    image_points = image_points[valid_mask]
    if len(object_points) < 4:
        return None
    camera_matrix = build_camera_matrix(camera_cfg or {"fx": 1000, "fy": 1000, "cx": 0, "cy": 0})
    dist_coeffs = np.zeros(4)
    ok, rvec, tvec, inliers = cv2.solvePnPRansac(
        object_points,
        image_points.astype(np.float32),
        camera_matrix,
        dist_coeffs,
        useExtrinsicGuess=False,
        reprojectionError=4.0,
        confidence=0.99,
        iterationsCount=100
    )
    if not ok:
        return None
    rot_mat, _ = cv2.Rodrigues(rvec)
    return {
        "R": rot_mat.tolist(),
        "t": tvec.reshape(-1).tolist(),
        "inliers": inliers.reshape(-1).tolist() if inliers is not None else [],
    }


__all__ = ["estimate_pose_pnp", "build_camera_matrix"]
