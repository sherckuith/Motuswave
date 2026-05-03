from __future__ import annotations

import numpy as np

from motuswave.processing.synchronization import estimate_lag_cross_correlation, manual_lag_seconds


def test_cross_correlation_estimates_known_positive_lag() -> None:
    fs = 100.0
    t = np.arange(0, 10, 1 / fs)
    source = np.sin(2 * np.pi * 3 * t) * np.hanning(t.size)
    delay_samples = 37
    receiver = np.roll(source, delay_samples)
    receiver[:delay_samples] = 0

    lag, score = estimate_lag_cross_correlation(source, receiver, fs, max_lag_seconds=1.0)

    assert abs(lag - delay_samples / fs) <= 1 / fs
    assert score > 0.8


def test_manual_lag_is_receiver_minus_source() -> None:
    assert manual_lag_seconds(1.25, 1.50) == 0.25
