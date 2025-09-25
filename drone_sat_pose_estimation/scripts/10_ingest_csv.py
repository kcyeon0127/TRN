#!/usr/bin/env python
"""Convert raw telemetry CSV into the standardized Parquet schema."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

STANDARD_COLUMNS = {
    "Time": "timestamp",
    "timestamp": "timestamp",
    "Roll": "roll",
    "Pitch": "pitch",
    "Yaw": "yaw",
    "Altitude": "alt_msl",
    "AltitudeMSL": "alt_msl",
    "Latitude": "lat",
    "Longitude": "lon",
    "X": "x_local",
    "Y": "y_local",
    "Z": "z_local",
    "Vx": "vx",
    "Vy": "vy",
    "Vz": "vz",
    "Ax": "ax",
    "Ay": "ay",
    "Az": "az",
    "event": "event",
    "Event": "event",
}

TARGET_DTYPE = {
    "timestamp": "int64",
    "roll": "float32",
    "pitch": "float32",
    "yaw": "float32",
    "alt_msl": "float32",
    "lat": "float64",
    "lon": "float64",
    "x_local": "float64",
    "y_local": "float64",
    "z_local": "float64",
    "vx": "float32",
    "vy": "float32",
    "vz": "float32",
    "ax": "float32",
    "ay": "float32",
    "az": "float32",
    "event": "string",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, required=True, help="Input telemetry CSV file.")
    parser.add_argument("--out", type=Path, required=True, help="Output Parquet file.")
    parser.add_argument(
        "--timestamp-col",
        default="Time",
        help="Column containing timestamps (seconds or ISO8601).",
    )
    parser.add_argument(
        "--timestamp-unit",
        choices=["s", "ms", "us", "ns"],
        default="ms",
        help="Unit of the numeric timestamp column.",
    )
    parser.add_argument(
        "--drop-na",
        action="store_true",
        help="Drop rows with missing essential pose fields instead of forward-filling.",
    )
    return parser.parse_args()


def _parse_relative_timestamp(value: str) -> int:
    """Convert mm:ss(.subsec) style 문자열을 나노초 단위 정수로 변환."""
    value = value.strip()
    if not value:
        return 0
    parts = value.split(":")
    try:
        parts_f = [float(p) for p in parts]
    except ValueError as exc:
        raise ValueError(f"Unsupported relative timestamp format: {value}") from exc

    if len(parts_f) == 1:
        total_seconds = parts_f[0]
    elif len(parts_f) == 2:
        minutes, seconds = parts_f
        total_seconds = minutes * 60.0 + seconds
    elif len(parts_f) == 3:
        hours, minutes, seconds = parts_f
        total_seconds = hours * 3600.0 + minutes * 60.0 + seconds
    else:
        raise ValueError(f"Unsupported relative timestamp format: {value}")

    return int(total_seconds * 1_000_000_000)


def normalize_timestamp(series: pd.Series, unit: str) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        factor = {
            "s": 1e9,
            "ms": 1e6,
            "us": 1e3,
            "ns": 1.0,
        }[unit]
        return (series.astype("float64") * factor).round().astype("int64")

    sample = series.dropna().astype(str).iloc[0] if not series.dropna().empty else ""
    if ":" in sample and not sample.startswith("20"):
        # 상대 시간(mm:ss.s) 형식 처리
        return series.astype(str).apply(_parse_relative_timestamp).astype("int64")
    timestamps = pd.to_datetime(series, utc=True)
    return timestamps.view("int64")


def main() -> None:
    args = parse_args()
    df = pd.read_csv(args.csv)

    rename_map = {
        src: dst
        for src, dst in STANDARD_COLUMNS.items()
        if src in df.columns and STANDARD_COLUMNS[src] not in df.columns
    }
    df = df.rename(columns=rename_map)

    if args.timestamp_col not in df.columns:
        raise KeyError(f"Timestamp column '{args.timestamp_col}' not found in {args.csv}")

    df["timestamp"] = normalize_timestamp(df[args.timestamp_col], args.timestamp_unit)

    # Ensure all target columns exist even if missing in input.
    for col in TARGET_DTYPE:
        if col not in df.columns:
            df[col] = pd.Series(np.nan, index=df.index, dtype=TARGET_DTYPE[col])

    essential = ["roll", "pitch", "yaw", "lat", "lon", "alt_msl"]
    if args.drop_na:
        df = df.dropna(subset=essential)
    else:
        df[essential] = df[essential].ffill()

    df = df[list(TARGET_DTYPE.keys())]
    df = df.astype(TARGET_DTYPE)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(args.out, engine="pyarrow")
    print(f"[ingest] Wrote {len(df)} rows to {args.out}")


if __name__ == "__main__":
    main()
