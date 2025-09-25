from __future__ import annotations

import numpy as np
import pandas as pd

from src.time_sync.sync import align_to_frames


def test_align_to_frames_basic():
    df = pd.DataFrame({"timestamp": np.arange(0, 10) * 1_000_000_000})
    frames = [1_500_000_000, 4_500_000_000]
    aligned = align_to_frames(df, frames, max_diff_ns=1_000_000_000)
    assert len(aligned) == 2
