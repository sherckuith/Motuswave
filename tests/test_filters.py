"""Tests del módulo de filtros sísmicos."""
import numpy as np
import pytest

from motuswave.processing import filters as F


def make_sine(freq: float, duration: float, fs: float = 100.0) -> np.ndarray:
    t = np.arange(int(duration * fs)) / fs
    return np.sin(2 * np.pi * freq * t)

def test_remove_mean():
    data = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    result = F.remove_mean(data)
    assert abs(np.mean(result)) < 1e-10

def test_detrend_linear():
    x = np.arange(100, dtype=float)
    trend = 0.5 * x + 10.0
    noise = np.random.default_rng(42).normal(0, 0.01, len(x))
    data = trend + noise
    result = F.detrend_signal(data, kind="linear")
    assert abs(np.mean(result)) < 0.1

def test_bandpass_preserves_length():
    data = make_sine(5.0, 10.0, fs=100.0)
    result = F.butterworth_filter(data, fs=100.0, filter_type="bandpass", lowcut=1.0, highcut=40.0)
    assert len(result) == len(data)

def test_highpass_attenuates_low():
    low_freq_signal = make_sine(1.0, 10.0, fs=100.0)
    result = F.butterworth_filter(low_freq_signal, fs=100.0, filter_type="highpass", lowcut=5.0, order=4)
    assert np.max(np.abs(result[100:-100])) < np.max(np.abs(low_freq_signal)) * 0.1

def test_lowpass_attenuates_high():
    high_freq_signal = make_sine(40.0, 10.0, fs=100.0)
    result = F.butterworth_filter(high_freq_signal, fs=100.0, filter_type="lowpass", highcut=10.0, order=4)
    assert np.max(np.abs(result[100:-100])) < np.max(np.abs(high_freq_signal)) * 0.1

def test_taper_reduces_endpoints():
    data = np.ones(1000)
    result = F.taper_signal(data, max_percentage=0.1)
    assert result[0] < 0.5
    assert result[-1] < 0.5
    assert abs(result[500]) == pytest.approx(1.0, abs=0.01)

def test_integrate_differentiates():
    data = np.ones(100)
    result = F.integrate_signal(data, fs=100.0)
    assert result[-1] > result[0]
