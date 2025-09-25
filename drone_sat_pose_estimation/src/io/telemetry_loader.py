"""Telemetry I/O utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

REQUIRED_COLUMNS = {
    "timestamp",
    "roll",
    "pitch",
    "yaw",
    "lat",
    "lon",
    "alt_msl",
}


def load_telemetry(path: str | Path) -> pd.DataFrame:
    """Load telemetry parquet/CSV into the standard schema."""
    path = Path(path)
    if path.suffix == ".parquet":
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Telemetry file {path} missing columns: {sorted(missing)}")
    return df


def subset_by_time(df: pd.DataFrame, start_ns: int | None, end_ns: int | None) -> pd.DataFrame:
    mask = pd.Series(True, index=df.index)
    if start_ns is not None:
        mask &= df["timestamp"] >= start_ns
    if end_ns is not None:
        mask &= df["timestamp"] <= end_ns
    return df.loc[mask].reset_index(drop=True)


def iter_batches(df: pd.DataFrame, batch_size: int) -> Iterable[pd.DataFrame]:
    for i in range(0, len(df), batch_size):
        yield df.iloc[i : i + batch_size]


__all__ = ["load_telemetry", "subset_by_time", "iter_batches"]
