"""Tests del módulo de sincronización."""
import numpy as np

from motuswave.processing.synchronization import estimate_lag_cross_correlation, manual_lag_seconds


def make_pulse(n: int, pos: int, width: int = 5) -> np.ndarray:
    data = np.zeros(n)
    data[max(0, pos):min(n, pos + width)] = 1.0
    return data

def test_cross_correlation_zero_lag():
    a = np.random.default_rng(42).normal(0, 1, 2000)
    lag, score = estimate_lag_cross_correlation(a, a, fs=100.0)
    assert abs(lag) < 0.01

def test_cross_correlation_known_lag():
    fs = 100.0
    n = 3000
    a = make_pulse(n, 200, width=20)
    b = np.roll(a, 50)  # 0.5 s
    lag, score = estimate_lag_cross_correlation(a, b, fs=fs, max_lag_seconds=2.0)
    assert abs(lag - 0.5) < 0.05

def test_manual_lag():
    lag = manual_lag_seconds(source_pick_s=1.0, receiver_pick_s=1.5)
    assert abs(lag - 0.5) < 1e-9
