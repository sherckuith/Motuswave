"""Arrival picking contracts for Fase 4."""

from __future__ import annotations

import numpy as np


def detect_first_arrival(
    signal: np.ndarray,
    fs: float,
    method: str = "sta_lta",
    config: dict | None = None,
) -> float:
    """Future first-arrival picker using STA/LTA, AIC or manual constraints."""

    raise NotImplementedError("Arrival picking is scheduled for Fase 4.")
