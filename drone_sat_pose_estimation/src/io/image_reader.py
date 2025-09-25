"""Image and video reading helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator, Tuple

import cv2
import numpy as np


def iter_frames(path: str | Path, stride: int = 1) -> Iterator[Tuple[int, np.ndarray]]:
    path = Path(path)
    if path.is_dir():
        for idx, file in enumerate(sorted(path.glob("*.png"))):
            if idx % stride:
                continue
            frame = cv2.imread(str(file), cv2.IMREAD_COLOR)
            if frame is None:
                continue
            yield idx, frame
    else:
        cap = cv2.VideoCapture(str(path))
        if not cap.isOpened():
            raise RuntimeError(f"Unable to open video: {path}")
        idx = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if idx % stride == 0:
                yield idx, frame
            idx += 1
        cap.release()


def read_image(path: str | Path) -> np.ndarray:
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(path)
    return image


__all__ = ["iter_frames", "read_image"]
