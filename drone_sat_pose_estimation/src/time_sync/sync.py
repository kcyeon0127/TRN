"""Time synchronization helpers between telemetry and frame timestamps."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

import numpy as np
import pandas as pd


def align_to_frames(telemetry: pd.DataFrame, frame_times_ns: Iterable[int], max_diff_ns: int) -> pd.DataFrame:
    """Align telemetry rows to frame timestamps using nearest neighbor."""
    frame_times = np.array(list(frame_times_ns), dtype="int64")
    tele_times = telemetry["timestamp"].to_numpy(dtype="int64")
    indices = np.searchsorted(tele_times, frame_times)
    aligned_rows: List[int] = []
    for idx, frame_time in zip(indices, frame_times):
        candidates = []
        if idx < len(tele_times):
            candidates.append(idx)
        if idx > 0:
            candidates.append(idx - 1)
        if not candidates:
            aligned_rows.append(-1)
            continue
        best = min(candidates, key=lambda i: abs(tele_times[i] - frame_time))
        if abs(tele_times[best] - frame_time) <= max_diff_ns:
            aligned_rows.append(best)
        else:
            aligned_rows.append(-1)
    mask = np.array(aligned_rows) >= 0
    result = telemetry.iloc[np.array(aligned_rows)[mask]].copy()
    result["frame_timestamp"] = frame_times[mask]
    return result.reset_index(drop=True)


@dataclass(slots=True)
class InterpolatedTelemetry:
    timestamp: int
    roll: float
    pitch: float
    yaw: float
    alt_msl: float


def interpolate_orientation(telemetry: pd.DataFrame, timestamp_ns: int) -> InterpolatedTelemetry:
    """Linear interpolation of Euler angles around the given timestamp."""
    df = telemetry.sort_values("timestamp")
    before = df[df["timestamp"] <= timestamp_ns].tail(1)
    after = df[df["timestamp"] >= timestamp_ns].head(1)
    if before.empty:
        before = after
    if after.empty:
        after = before
    t0, t1 = before["timestamp"].iloc[0], after["timestamp"].iloc[0]
    w = 0.0 if t1 == t0 else (timestamp_ns - t0) / (t1 - t0)
    cols = ["roll", "pitch", "yaw", "alt_msl"]
    values = before[cols].iloc[0] * (1 - w) + after[cols].iloc[0] * w
    return InterpolatedTelemetry(int(timestamp_ns), *values.to_list())


__all__ = ["align_to_frames", "InterpolatedTelemetry", "interpolate_orientation"]
