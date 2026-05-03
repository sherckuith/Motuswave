"""Spectrogram helpers for future analysis panels."""

from __future__ import annotations

import numpy as np
from scipy.signal import spectrogram as scipy_spectrogram


def compute_spectrogram(signal: np.ndarray, fs: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute a basic spectrogram for preview/export workflows."""

    return scipy_spectrogram(np.asarray(signal, dtype=float), fs=fs)
