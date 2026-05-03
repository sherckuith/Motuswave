"""Spatial interpolation helpers for map products."""

from __future__ import annotations

import json

import numpy as np


def interpolate_idw(points: np.ndarray, values: np.ndarray, grid: np.ndarray, power: float = 2.0) -> np.ndarray:
    """Interpolate values at grid points using inverse-distance weighting."""

    pts = np.asarray(points, dtype=float)
    vals = np.asarray(values, dtype=float)
    grd = np.asarray(grid, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 2:
        raise ValueError("points must have shape (n, 2)")
    if grd.ndim != 2 or grd.shape[1] != 2:
        raise ValueError("grid must have shape (m, 2)")
    if vals.shape[0] != pts.shape[0]:
        raise ValueError("values length must match points")
    if power <= 0:
        raise ValueError("power must be positive")
    output = np.empty(grd.shape[0], dtype=float)
    for i, target in enumerate(grd):
        distances = np.linalg.norm(pts - target, axis=1)
        exact = np.where(distances <= 1e-12)[0]
        if exact.size:
            output[i] = vals[int(exact[0])]
            continue
        weights = 1.0 / np.power(distances, power)
        output[i] = float(np.sum(weights * vals) / np.sum(weights))
    return output


def interpolate_kriging(*args, **kwargs):
    """Future kriging interpolation contract."""

    raise NotImplementedError("Kriging is scheduled for a later mapping phase.")


def interpolate_rbf(*args, **kwargs):
    """Future radial basis function interpolation contract."""

    raise NotImplementedError("RBF interpolation is scheduled for a later mapping phase.")


def export_geojson(*args, **kwargs):
    """Export point values as a GeoJSON FeatureCollection string."""

    points = np.asarray(args[0], dtype=float)
    values = np.asarray(args[1], dtype=float)
    property_name = kwargs.get("property_name", "value")
    if points.ndim != 2 or points.shape[1] != 2:
        raise ValueError("points must have shape (n, 2)")
    features = []
    for point, value in zip(points, values, strict=True):
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [float(point[0]), float(point[1])]},
                "properties": {
                    property_name: float(value),
                    "warning": "Interpolated maps are mathematical surfaces, not continuous direct measurements.",
                },
            }
        )
    return json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False)
