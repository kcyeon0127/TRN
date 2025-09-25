"""Feature detection utilities."""

from __future__ import annotations

import cv2

from src.utils.registry import Registry

DETECTORS = Registry()


@DETECTORS.register("orb")
def build_orb_detector() -> cv2.Feature2D:
    return cv2.ORB_create()


@DETECTORS.register("sift")
def build_sift_detector() -> cv2.Feature2D:
    return cv2.SIFT_create()


@DETECTORS.register("fast")
def build_fast_detector() -> cv2.Feature2D:
    return cv2.FastFeatureDetector_create()


def build_detector(name: str) -> cv2.Feature2D:
    return DETECTORS.build(name)


__all__ = ["build_detector", "DETECTORS"]
