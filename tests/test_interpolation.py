from __future__ import annotations

import json

import numpy as np

from motuswave.processing.interpolation import export_geojson, interpolate_idw


def test_interpolate_idw_exact_point_and_grid_values() -> None:
    points = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    values = np.array([100.0, 200.0, 300.0])
    grid = np.array([[0.0, 0.0], [0.5, 0.5]])

    interpolated = interpolate_idw(points, values, grid)

    assert interpolated[0] == 100.0
    assert 100.0 < interpolated[1] < 300.0


def test_export_geojson_returns_feature_collection() -> None:
    payload = export_geojson(
        np.array([[1.0, -2.0], [3.0, -4.0]]),
        np.array([0.5, 1.5]),
        property_name="period_s",
    )
    decoded = json.loads(payload)

    assert decoded["type"] == "FeatureCollection"
    assert decoded["features"][0]["properties"]["period_s"] == 0.5
