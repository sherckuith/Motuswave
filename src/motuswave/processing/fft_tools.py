"""FFT utilities reserved for HVSR and spectral products."""

from __future__ import annotations

import numpy as np


def amplitude_spectrum(signal: np.ndarray, fs: float) -> tuple[np.ndarray, np.ndarray]:
    """Return one-sided FFT frequencies and amplitudes for a signal."""

    data = np.asarray(signal, dtype=float)
    freqs = np.fft.rfftfreq(data.size, d=1.0 / fs)
    amps = np.abs(np.fft.rfft(data))
    return freqs, amps
