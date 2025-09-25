"""Minimal visual odometry pipeline stub."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import cv2
import numpy as np

from .detection import build_detector
from .matching import build_matcher


def run_visual_odometry(frames_dir: Path, camera_cfg_path: Path) -> Dict[str, np.ndarray]:
    detector = build_detector("orb")
    matcher = build_matcher("bf")
    frame_paths = sorted(frames_dir.glob("*.png"))
    if len(frame_paths) < 2:
        raise ValueError("Need at least two frames for VO")

    poses = [np.eye(4)]
    prev_kp, prev_des = None, None
    prev_frame = None

    for idx, frame_path in enumerate(frame_paths):
        frame = cv2.imread(str(frame_path), cv2.IMREAD_GRAYSCALE)
        if frame is None:
            continue
        kp, des = detector.detectAndCompute(frame, None)
        if prev_kp is None:
            prev_kp, prev_des, prev_frame = kp, des, frame
            continue
        if prev_des is None or des is None:
            prev_kp, prev_des, prev_frame = kp, des, frame
            continue
        matches = matcher.knnMatch(prev_des, des, k=2)
        good = []
        for m, n in matches:
            if m.distance < 0.75 * n.distance:
                good.append(m)
        if len(good) < 8:
            prev_kp, prev_des, prev_frame = kp, des, frame
            continue
        pts_prev = np.float32([prev_kp[m.queryIdx].pt for m in good])
        pts_curr = np.float32([kp[m.trainIdx].pt for m in good])
        E, mask = cv2.findEssentialMat(pts_curr, pts_prev, method=cv2.RANSAC, prob=0.999, threshold=1.0)
        if E is None:
            prev_kp, prev_des, prev_frame = kp, des, frame
            continue
        _, R, t, _ = cv2.recoverPose(E, pts_curr, pts_prev)
        pose = poses[-1] @ compose_rt(R, t)
        poses.append(pose)
        prev_kp, prev_des, prev_frame = kp, des, frame
    trajectory = np.stack(poses)
    timestamps = np.arange(len(trajectory))
    return {"poses": trajectory, "timestamps": timestamps}


def compose_rt(R: np.ndarray, t: np.ndarray) -> np.ndarray:
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = t.reshape(3)
    return T


__all__ = ["run_visual_odometry"]
