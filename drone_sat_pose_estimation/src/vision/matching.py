"""Feature matching utilities."""

from __future__ import annotations

import cv2

from src.utils.registry import Registry

MATCHERS = Registry()


@MATCHERS.register("bf")
def build_bruteforce() -> cv2.DescriptorMatcher:
    return cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)


@MATCHERS.register("flann")
def build_flann() -> cv2.DescriptorMatcher:
    index_params = dict(algorithm=1, trees=5)
    search_params = dict(checks=50)
    return cv2.FlannBasedMatcher(index_params, search_params)


def build_matcher(name: str) -> cv2.DescriptorMatcher:
    return MATCHERS.build(name)


__all__ = ["build_matcher", "MATCHERS"]
