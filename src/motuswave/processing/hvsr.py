"""HVSR/Nakamura processing for Fase 3."""

from __future__ import annotations

import numpy as np
from scipy import signal

from motuswave.core.models import HVSRResult, PeakCandidate
from motuswave.processing.konno_ohmachi import konno_ohmachi_smoothing
from motuswave.processing.sesame import evaluate_sesame_criteria


def compute_hvsr(z: np.ndarray, n: np.ndarray, e: np.ndarray, fs: float, config: dict) -> HVSRResult:
    """Compute an initial HVSR curve from triaxial ambient-vibration data.

    The workflow is non-interactive and suitable for reproducible first-pass
    analysis: remove mean, split into overlapping windows, apply Hanning taper,
    compute FFT amplitudes, smooth with Konno-Ohmachi and average in log space.
    Manual final peak selection can refine the returned `selected_peak`.
    """

    z_arr, n_arr, e_arr = _equal_length(z, n, e)
    if fs <= 0:
        raise ValueError("fs must be positive")
    window_length_s = float(config.get("window_length_s", 20.48))
    step_fraction = float(config.get("step_fraction", 0.5))
    bandwidth = float(config.get("konno_bandwidth", 40.0))
    min_freq = float(config.get("min_freq_hz", 0.2))
    max_freq = float(config.get("max_freq_hz", min(20.0, fs / 2.0 * 0.95)))
    nperseg = max(16, int(round(window_length_s * fs)))
    if z_arr.size < nperseg:
        nperseg = z_arr.size
    step = max(1, int(round(nperseg * step_fraction)))
    curves: list[np.ndarray] = []
    freqs_out: np.ndarray | None = None

    for start in range(0, z_arr.size - nperseg + 1, step):
        stop = start + nperseg
        zw = _prepare_window(z_arr[start:stop])
        nw = _prepare_window(n_arr[start:stop])
        ew = _prepare_window(e_arr[start:stop])
        taper = np.hanning(nperseg)
        zw *= taper
        nw *= taper
        ew *= taper
        freqs = np.fft.rfftfreq(nperseg, d=1.0 / fs)
        z_amp = konno_ohmachi_smoothing(freqs, np.abs(np.fft.rfft(zw)), bandwidth)
        n_amp = konno_ohmachi_smoothing(freqs, np.abs(np.fft.rfft(nw)), bandwidth)
        e_amp = konno_ohmachi_smoothing(freqs, np.abs(np.fft.rfft(ew)), bandwidth)
        mask = (freqs >= min_freq) & (freqs <= max_freq)
        if not np.any(mask):
            continue
        vertical = np.maximum(z_amp[mask], 1e-20)
        horizontal = np.sqrt((n_amp[mask] ** 2 + e_amp[mask] ** 2) / 2.0)
        curves.append(horizontal / vertical)
        freqs_out = freqs[mask]

    if not curves or freqs_out is None:
        raise ValueError("No valid HVSR windows were generated")
    stack = np.vstack(curves)
    log_stack = np.log(np.maximum(stack, 1e-20))
    hvsr_curve = np.exp(np.mean(log_stack, axis=0))
    std_curve = np.std(log_stack, axis=0)
    peak = detect_hvsr_peak(freqs_out, hvsr_curve, config)
    result = HVSRResult(
        station_id=str(config.get("station_id", "")),
        frequencies_hz=freqs_out.tolist(),
        hvsr_curve=hvsr_curve.tolist(),
        std_curve=std_curve.tolist(),
        selected_peak=peak,
    )
    result.sesame = evaluate_sesame_criteria(result)
    return result


def detect_hvsr_peak(freqs: np.ndarray, hvsr_curve: np.ndarray, config: dict) -> PeakCandidate:
    """Detect the largest local HVSR peak inside a configured frequency range."""

    f = np.asarray(freqs, dtype=float)
    y = np.asarray(hvsr_curve, dtype=float)
    if f.shape != y.shape or f.size == 0:
        raise ValueError("freqs and hvsr_curve must be non-empty arrays with equal shape")
    min_freq = float(config.get("min_freq_hz", np.nanmin(f[f > 0]) if np.any(f > 0) else 0.0))
    max_freq = float(config.get("max_freq_hz", np.nanmax(f)))
    mask = (f >= min_freq) & (f <= max_freq) & np.isfinite(y)
    if not np.any(mask):
        raise ValueError("No HVSR samples inside peak search range")
    local_f = f[mask]
    local_y = y[mask]
    peaks, _ = signal.find_peaks(local_y)
    idx = int(peaks[np.argmax(local_y[peaks])]) if peaks.size else int(np.argmax(local_y))
    freq = float(local_f[idx])
    amp = float(local_y[idx])
    confidence = float(min(1.0, max(0.0, (amp - np.median(local_y)) / max(amp, 1e-12))))
    return PeakCandidate(
        frequency_hz=freq,
        period_s=1.0 / freq if freq > 0 else float("inf"),
        amplitude=amp,
        confidence=confidence,
        notes="Automatic first-pass HVSR peak; manual technical review recommended.",
    )


def anti_trigger_sta_lta(
    signal: np.ndarray,
    fs: float,
    sta_s: float,
    lta_s: float,
    min_threshold: float,
    max_threshold: float,
) -> list[tuple[float, float]]:
    """Return accepted windows whose STA/LTA ratio stays inside thresholds."""

    data = np.asarray(signal, dtype=float)
    if fs <= 0 or sta_s <= 0 or lta_s <= 0:
        raise ValueError("fs, sta_s and lta_s must be positive")
    sta_n = max(1, int(round(sta_s * fs)))
    lta_n = max(sta_n + 1, int(round(lta_s * fs)))
    energy = np.abs(data - np.nanmean(data))
    sta = np.convolve(energy, np.ones(sta_n) / sta_n, mode="same")
    lta = np.convolve(energy, np.ones(lta_n) / lta_n, mode="same")
    ratio = sta / np.maximum(lta, 1e-12)
    window_n = lta_n
    accepted: list[tuple[float, float]] = []
    for start in range(0, data.size - window_n + 1, window_n):
        stop = start + window_n
        segment = ratio[start:stop]
        if np.nanmax(segment) <= max_threshold and np.nanmin(segment) >= min_threshold:
            accepted.append((start / fs, stop / fs))
    return accepted


def _equal_length(*arrays: np.ndarray) -> tuple[np.ndarray, ...]:
    prepared = tuple(np.nan_to_num(np.asarray(arr, dtype=float), nan=0.0) for arr in arrays)
    n = min(arr.size for arr in prepared)
    if n == 0:
        raise ValueError("HVSR input arrays must not be empty")
    return tuple(arr[:n] for arr in prepared)


def _prepare_window(window: np.ndarray) -> np.ndarray:
    arr = np.asarray(window, dtype=float).copy()
    arr -= np.mean(arr)
    return signal.detrend(arr, type="linear")
