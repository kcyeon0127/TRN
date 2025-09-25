from __future__ import annotations

import numpy as np

from src.vision.pnp import build_camera_matrix


def test_build_camera_matrix():
    cfg = {"fx": 1000, "fy": 1000, "cx": 500, "cy": 400}
    K = build_camera_matrix(cfg)
    assert K.shape == (3, 3)
    assert K[0, 0] == 1000
