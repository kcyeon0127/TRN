#!/usr/bin/env python
"""Pre-process orthophoto, DEM, and SAR data into a common grid."""

from __future__ import annotations

import argparse
from pathlib import Path

import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rgb", type=Path, required=True, help="Input orthophoto (GeoTIFF).")
    parser.add_argument("--dem", type=Path, help="Input DEM (GeoTIFF).")
    parser.add_argument("--sar", type=Path, help="Optional SAR raster.")
    parser.add_argument("--out", type=Path, required=True, help="Output directory.")
    parser.add_argument("--target-crs", default="EPSG:32652", help="Target CRS EPSG code.")
    parser.add_argument("--resolution", type=float, help="Target pixel size.")
    return parser.parse_args()


def reproject_raster(src_path: Path, dst_path: Path, dst_crs: str, resolution: float | None) -> None:
    with rasterio.open(src_path) as src:
        transform, width, height = calculate_default_transform(
            src.crs, dst_crs, src.width, src.height, *src.bounds, resolution=resolution
        )
        kwargs = src.meta.copy()
        kwargs.update({"crs": dst_crs, "transform": transform, "width": width, "height": height})
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        with rasterio.open(dst_path, "w", **kwargs) as dst:
            for i in range(1, src.count + 1):
                reproject(
                    source=rasterio.band(src, i),
                    destination=rasterio.band(dst, i),
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=transform,
                    dst_crs=dst_crs,
                    resampling=Resampling.bilinear,
                )
    print(f"[ortho] Reprojected {src_path.name} -> {dst_path}")


def main() -> None:
    args = parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    reproject_raster(args.rgb, args.out / "ortho_rgb.tif", args.target_crs, args.resolution)
    if args.dem and args.dem.exists():
        reproject_raster(args.dem, args.out / "dem.tif", args.target_crs, args.resolution)
    if args.sar and args.sar.exists():
        reproject_raster(args.sar, args.out / "sar.tif", args.target_crs, args.resolution)


if __name__ == "__main__":
    main()
