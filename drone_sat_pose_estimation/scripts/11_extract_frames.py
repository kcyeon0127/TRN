#!/usr/bin/env python
"""Extract frames from a drone video or image directory into a standardized layout."""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, help="Path to input video file.")
    parser.add_argument("--images", type=Path, help="Existing image directory.")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for frames.")
    parser.add_argument("--stride", type=int, default=1, help="Frame extraction stride.")
    return parser.parse_args()


def extract_from_video(video_path: Path, out_dir: Path, stride: int) -> None:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video: {video_path}")

    out_dir.mkdir(parents=True, exist_ok=True)
    idx = 0
    saved = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % stride == 0:
            name = out_dir / f"frame_{idx:06d}.png"
            cv2.imwrite(str(name), frame)
            saved += 1
        idx += 1
    cap.release()
    print(f"[extract] Saved {saved} frames to {out_dir}")


def copy_images(images_path: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for src in sorted(images_path.glob("*")):
        if src.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            continue
        dst = out_dir / src.name
        if dst.exists():
            continue
        dst.write_bytes(src.read_bytes())
    print(f"[extract] Copied frames into {out_dir}")


def main() -> None:
    args = parse_args()
    if args.video and args.video.exists():
        extract_from_video(args.video, args.out, args.stride)
    elif args.images and args.images.exists():
        copy_images(args.images, args.out)
    else:
        raise SystemExit("Provide either --video or --images")


if __name__ == "__main__":
    main()
