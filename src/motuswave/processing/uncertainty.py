"""Uncertainty helpers reserved for future HVSR/RAASW products."""

from __future__ import annotations

import numpy as np


def coefficient_of_variation(values: np.ndarray) -> float:
    """Return std/mean for positive scientific measurements."""

    arr = np.asarray(values, dtype=float)
    mean = float(np.mean(arr))
    if mean == 0:
        return float("nan")
    return float(np.std(arr, ddof=1) / mean)
