"""Digital filters and simple signal transforms."""

from __future__ import annotations

import numpy as np
from scipy import signal

from motuswave.core.exceptions import ProcessingError


def remove_mean(data: np.ndarray) -> np.ndarray:
    """Return data with its mean removed."""

    arr = np.asarray(data, dtype=float)
    return arr - np.nanmean(arr)


def detrend_signal(data: np.ndarray, kind: str = "linear", polynomial_order: int = 2) -> np.ndarray:
    """Detrend data using constant, linear or polynomial models."""

    arr = np.asarray(data, dtype=float)
    if kind == "constant":
        return signal.detrend(arr, type="constant")
    if kind == "linear":
        return signal.detrend(arr, type="linear")
    if kind == "polynomial":
        x = np.arange(arr.size, dtype=float)
        coeffs = np.polyfit(x, arr, polynomial_order)
        return arr - np.polyval(coeffs, x)
    raise ProcessingError(f"Unsupported detrend kind: {kind}")


def taper_signal(data: np.ndarray, max_percentage: float = 0.05, window: str = "hann") -> np.ndarray:
    """Apply a symmetric taper to the edges of the signal."""

    arr = np.asarray(data, dtype=float)
    if not 0 <= max_percentage <= 0.5:
        raise ProcessingError("max_percentage must be between 0 and 0.5")
    edge = int(arr.size * max_percentage)
    if edge == 0:
        return arr.copy()
    if window in {"hann", "hanning"}:
        full = signal.windows.hann(edge * 2)
    elif window == "cosine":
        full = signal.windows.cosine(edge * 2)
    else:
        raise ProcessingError(f"Unsupported taper window: {window}")
    weights = np.ones(arr.size)
    weights[:edge] = full[:edge]
    weights[-edge:] = full[-edge:]
    return arr * weights


def butterworth_filter(
    data: np.ndarray,
    fs: float,
    filter_type: str,
    lowcut: float | None = None,
    highcut: float | None = None,
    order: int = 4,
    zero_phase: bool = True,
) -> np.ndarray:
    """Apply highpass, lowpass or bandpass Butterworth filtering."""

    arr = np.asarray(data, dtype=float)
    nyquist = fs / 2.0
    if filter_type == "highpass":
        if lowcut is None:
            raise ProcessingError("highpass requires lowcut")
        wn: float | list[float] = lowcut / nyquist
        btype = "highpass"
    elif filter_type == "lowpass":
        if highcut is None:
            raise ProcessingError("lowpass requires highcut")
        wn = highcut / nyquist
        btype = "lowpass"
    elif filter_type == "bandpass":
        if lowcut is None or highcut is None:
            raise ProcessingError("bandpass requires lowcut and highcut")
        wn = [lowcut / nyquist, highcut / nyquist]
        btype = "bandpass"
    else:
        raise ProcessingError(f"Unsupported Butterworth filter: {filter_type}")
    sos = signal.butter(order, wn, btype=btype, output="sos")
    return signal.sosfiltfilt(sos, arr) if zero_phase else signal.sosfilt(sos, arr)


def notch_filter(
    data: np.ndarray,
    fs: float,
    frequency: float = 50.0,
    quality_factor: float = 30.0,
    zero_phase: bool = True,
) -> np.ndarray:
    """Apply an IIR notch filter."""

    arr = np.asarray(data, dtype=float)
    b, a = signal.iirnotch(frequency, quality_factor, fs=fs)
    return signal.filtfilt(b, a, arr) if zero_phase else signal.lfilter(b, a, arr)


def integrate_signal(data: np.ndarray, fs: float) -> np.ndarray:
    """Numerically integrate a time series."""

    return np.cumsum(np.asarray(data, dtype=float)) / fs


def differentiate_signal(data: np.ndarray, fs: float) -> np.ndarray:
    """Numerically differentiate a time series."""

    return np.gradient(np.asarray(data, dtype=float), 1.0 / fs)
