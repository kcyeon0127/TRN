from __future__ import annotations

import numpy as np
import pandas as pd

from src.fusion.ekf import AttitudePositionEKF
from src.utils.registry import ConfigRegistry


def test_ekf_predict_update(tmp_path):
    cfg = {
        "state": {
            "order": ["x", "y", "z", "vx", "vy", "vz", "roll", "pitch", "yaw"],
            "init_cov_diag": [1.0] * 9,
        }
    }
    ekf = AttitudePositionEKF(ConfigRegistry(cfg))
    tele_row = pd.Series({"timestamp": 0})
    ekf.predict(tele_row)
    measurement = type("Dummy", (), {"z": np.zeros(3), "R": np.eye(3)})
    ekf.update(measurement)
    assert ekf.state.shape[0] == 9
