"""Konno-Ohmachi logarithmic smoothing for HVSR spectra."""

from __future__ import annotations

import numpy as np


def konno_ohmachi_smoothing(
    freqs: np.ndarray,
    spectrum: np.ndarray,
    bandwidth: float = 40.0,
) -> np.ndarray:
    """Smooth a spectrum with the Konno-Ohmachi window.

    The implementation follows the standard logarithmic window:
    ``(sin(b log10(f/fc)) / (b log10(f/fc))) ** 4``. Frequencies at or below
    zero are ignored because the method is defined on a positive log-frequency
    axis. If a smoothing center cannot form a valid window, the original value
    is preserved.
    """

    freqs = np.asarray(freqs, dtype=float)
    spec = np.asarray(spectrum, dtype=float)
    if freqs.shape != spec.shape:
        raise ValueError("freqs and spectrum must have the same shape")
    if bandwidth <= 0:
        raise ValueError("bandwidth must be positive")

    smoothed = spec.copy()
    positive = freqs > 0
    f_pos = freqs[positive]
    s_pos = spec[positive]
    out = np.empty_like(s_pos, dtype=float)
    for i, center in enumerate(f_pos):
        x = bandwidth * np.log10(f_pos / center)
        weights = np.ones_like(x)
        nonzero = np.abs(x) > 1e-12
        weights[nonzero] = (np.sin(x[nonzero]) / x[nonzero]) ** 4
        total = float(np.sum(weights))
        out[i] = float(np.sum(weights * s_pos) / total) if total else s_pos[i]
    smoothed[positive] = out
    return smoothed
