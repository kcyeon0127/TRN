from __future__ import annotations

from src.geo.crs import LocalFrame, round_trip_test


def test_round_trip_precision():
    frame = LocalFrame.from_epsg(4326, 32652, (127.347, 36.363, 85.0))
    error = round_trip_test(frame, 127.35, 36.364, 120.0)
    assert error < 1e-6
