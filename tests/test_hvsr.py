from __future__ import annotations

import numpy as np

from motuswave.processing.hvsr import anti_trigger_sta_lta, compute_hvsr, detect_hvsr_peak


def test_compute_hvsr_returns_curve_and_peak_for_synthetic_peak() -> None:
    fs = 100.0
    t = np.arange(0, 120, 1 / fs)
    z = 0.5 * np.sin(2 * np.pi * 0.8 * t) + 0.2 * np.sin(2 * np.pi * 5.0 * t)
    n = z + 3.0 * np.sin(2 * np.pi * 2.0 * t)
    e = z + 3.0 * np.sin(2 * np.pi * 2.0 * t)

    result = compute_hvsr(z, n, e, fs, {"window_length_s": 20.48, "step_fraction": 0.5, "max_freq_hz": 5.0})

    assert result.frequencies_hz
    assert result.hvsr_curve
    assert result.selected_peak is not None
    assert abs(result.selected_peak.frequency_hz - 2.0) < 0.2
    assert result.selected_peak.amplitude > 2.0


def test_detect_hvsr_peak_finds_largest_peak_in_range() -> None:
    freqs = np.linspace(0.1, 10.0, 200)
    curve = 1.0 + 4.0 * np.exp(-((freqs - 1.5) ** 2) / 0.02)

    peak = detect_hvsr_peak(freqs, curve, {"min_freq_hz": 0.2, "max_freq_hz": 5.0})

    assert abs(peak.frequency_hz - 1.5) < 0.1
    assert peak.period_s > 0


def test_anti_trigger_sta_lta_rejects_transient_window() -> None:
    fs = 100.0
    signal = np.ones(int(fs * 30)) * 0.01
    signal[int(fs * 10): int(fs * 11)] = 10.0

    windows = anti_trigger_sta_lta(signal, fs, 0.5, 5.0, 0.2, 2.5)

    assert windows
    assert all(not (start <= 10.0 <= end) for start, end in windows)
