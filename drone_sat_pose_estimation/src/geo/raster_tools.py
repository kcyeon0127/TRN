"""Generic raster utilities: tiling, resampling, pyramid building."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Iterator, Tuple

import rasterio
from rasterio.enums import Resampling
from rasterio.windows import Window


def iter_tiles(path: str | Path, tile_size: int) -> Iterator[Tuple[Window, rasterio.Affine]]:
    with rasterio.open(path) as src:
        for row in range(0, src.height, tile_size):
            for col in range(0, src.width, tile_size):
                window = Window(col, row, tile_size, tile_size)
                yield window, src.window_transform(window)


def resample(path: str | Path, out: str | Path, scale: float, resampling: Resampling = Resampling.bilinear) -> None:
    with rasterio.open(path) as src:
        new_height = int(src.height * scale)
        new_width = int(src.width * scale)
        data = src.read(out_shape=(src.count, new_height, new_width), resampling=resampling)
        transform = src.transform * src.transform.scale((src.width / new_width), (src.height / new_height))
        profile = src.profile
        profile.update({"height": new_height, "width": new_width, "transform": transform})
        with rasterio.open(out, "w", **profile) as dst:
            dst.write(data)


def build_overviews(path: str | Path, factors: Iterable[int]) -> None:
    with rasterio.open(path, "r+") as dst:
        dst.build_overviews(list(factors), Resampling.nearest)
        dst.update_tags(ns="rio_overview", resampling="nearest")


__all__ = ["iter_tiles", "resample", "build_overviews"]
