"""Manual and automatic synchronization helpers."""

from __future__ import annotations

import numpy as np
from scipy import signal


def estimate_lag_cross_correlation(
    signal_a: np.ndarray,
    signal_b: np.ndarray,
    fs: float,
    max_lag_seconds: float = 2.0,
) -> tuple[float, float]:
    """
    Estimate the lag of signal B relative to signal A.

    Returns:
        lag_seconds: positive when B occurs after A.
        correlation_score: normalized correlation score between -1 and 1.
    """

    a = _standardize(np.asarray(signal_a, dtype=float))
    b = _standardize(np.asarray(signal_b, dtype=float))
    n = min(a.size, b.size)
    if n == 0:
        raise ValueError("Signals must not be empty")
    a = a[:n]
    b = b[:n]
    max_lag_samples = int(round(max_lag_seconds * fs))
    corr = signal.correlate(b, a, mode="full", method="auto")
    lags = signal.correlation_lags(b.size, a.size, mode="full")
    mask = np.abs(lags) <= max_lag_samples
    if not np.any(mask):
        raise ValueError("No lags available in requested range")
    corr_window = corr[mask]
    lags_window = lags[mask]
    best_index = int(np.argmax(np.abs(corr_window)))
    best_lag = int(lags_window[best_index])
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    score = float(corr_window[best_index] / denom) if denom else 0.0
    return best_lag / fs, max(-1.0, min(1.0, score))


def manual_lag_seconds(source_pick_s: float, receiver_pick_s: float) -> float:
    """Return manual lag as receiver arrival minus source pick."""

    return receiver_pick_s - source_pick_s


def _standardize(data: np.ndarray) -> np.ndarray:
    arr = np.nan_to_num(data.astype(float), nan=0.0, posinf=0.0, neginf=0.0)
    arr = arr - np.mean(arr)
    std = np.std(arr)
    return arr / std if std else arr
