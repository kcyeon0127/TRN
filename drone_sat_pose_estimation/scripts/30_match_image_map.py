#!/usr/bin/env python
"""Match drone frames to orthophoto tiles and dump correspondences/PnP solutions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import rasterio
from rasterio.transform import xy as transform_xy


# 프로젝트 루트 경로를 PYTHONPATH에 추가해 src 패키지를 임포트 가능하게 함
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.vision.detection import build_detector
from src.vision.matching import build_matcher
from src.vision.pnp import estimate_pose_pnp
from src.vision.homography import estimate_homography


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames", type=Path, required=True, help="Directory with drone frames.")
    parser.add_argument("--ortho", type=Path, required=True, help="Orthophoto GeoTIFF.")
    parser.add_argument("--dem", type=Path, help="DEM for 3D lifting.")
    parser.add_argument("--dump", type=Path, required=True, help="Output directory for matches JSON.")
    parser.add_argument("--limit", type=int, help="Limit number of frames.")
    parser.add_argument("--detector", default="orb", help="Feature detector backend name.")
    parser.add_argument("--matcher", default="bf", help="Feature matcher backend name.")
    return parser.parse_args()


def load_raster_as_bgr(path: Path) -> tuple[np.ndarray, rasterio.Affine]:
    """Rasterio로 GeoTIFF를 읽어 OpenCV가 다루는 BGR 이미지와 transform 반환."""
    with rasterio.open(path) as src:
        data = src.read().astype(np.float32)
        transform = src.transform
    if data.shape[0] >= 3:
        rgb = np.stack([data[0], data[1], data[2]], axis=-1)
    else:
        rgb = np.repeat(data[0][..., None], 3, axis=-1)
    nan_mask = np.isnan(rgb)
    if nan_mask.any():
        rgb[nan_mask] = 0.0
    min_val = np.nanmin(rgb)
    rgb -= min_val
    max_val = np.nanmax(rgb)
    if max_val <= 0:
        max_val = 1.0
    rgb /= max_val
    rgb_uint8 = np.clip(rgb * 255.0, 0, 255).astype(np.uint8)
    return cv2.cvtColor(rgb_uint8, cv2.COLOR_RGB2BGR), transform


def main() -> None:
    args = parse_args()
    args.dump.mkdir(parents=True, exist_ok=True)
    detector = build_detector(args.detector)
    matcher = build_matcher(args.matcher)

    frames = sorted([p for p in args.frames.glob("*.png")])
    if args.limit:
        frames = frames[: args.limit]

    ortho_path = Path(args.ortho)
    ortho = cv2.imread(str(ortho_path), cv2.IMREAD_COLOR)
    transform = None
    if ortho is None:
        ortho, transform = load_raster_as_bgr(ortho_path)
    else:
        with rasterio.open(ortho_path) as src:
            transform = src.transform

    ortho_keypoints, ortho_des = detector.detectAndCompute(ortho, None)
    if ortho_des is None or len(ortho_keypoints) == 0:
        raise RuntimeError("No features detected in orthophoto. Consider smoothing or downsampling.")

    for frame_path in frames:
        frame = cv2.imread(str(frame_path), cv2.IMREAD_COLOR)
        if frame is None:
            continue
        frame_kp, frame_des = detector.detectAndCompute(frame, None)
        if frame_des is None or len(frame_kp) == 0:
            continue
        matches = matcher.knnMatch(frame_des, ortho_des, k=2)

        good = []
        for m, n in matches:
            if m.distance < 0.75 * n.distance:
                good.append(m)
        if len(good) < 8:
            continue

        src_pts = np.float32([frame_kp[m.queryIdx].pt for m in good])
        dst_pts = np.float32([ortho_keypoints[m.trainIdx].pt for m in good])

        rows = dst_pts[:, 1]
        cols = dst_pts[:, 0]
        xs, ys = transform_xy(transform, rows, cols)
        map_pts_world = np.column_stack([xs, ys]).astype(np.float64)

        H, mask = estimate_homography(src_pts, dst_pts)
        pose = estimate_pose_pnp(src_pts, map_pts_world, Path(args.dem) if args.dem else None)

        dump_path = args.dump / f"{frame_path.stem}.json"
        payload = {
            "frame_id": frame_path.stem,
            "num_matches": len(good),
            "inliers": int(mask.sum()) if mask is not None else 0,
            "homography": H.tolist() if H is not None else None,
            "pose": pose,
        }
        dump_path.write_text(json.dumps(payload, indent=2))
        print(f"[match] Saved {dump_path}")


if __name__ == "__main__":
    main()
