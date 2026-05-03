"""Non-destructive preprocessing pipeline."""

from __future__ import annotations

from typing import Any

import numpy as np

from motuswave.core.models import ChannelData, ProcessingStep
from motuswave.processing.filters import (
    butterworth_filter,
    detrend_signal,
    differentiate_signal,
    integrate_signal,
    notch_filter,
    remove_mean,
    taper_signal,
)


def apply_processing_step(channel: ChannelData, step_name: str, **parameters: Any) -> ChannelData:
    """Apply one preprocessing step and append history without mutating original data."""

    fs = float(channel.metadata.sampling_rate or 1.0)
    source = channel.active_data()
    if step_name == "remove_mean":
        result = remove_mean(source)
    elif step_name == "detrend":
        result = detrend_signal(source, parameters.get("kind", "linear"), parameters.get("polynomial_order", 2))
    elif step_name == "taper":
        result = taper_signal(source, parameters.get("max_percentage", 0.05), parameters.get("window", "hann"))
    elif step_name in {"highpass", "lowpass", "bandpass"}:
        result = butterworth_filter(
            source,
            fs=fs,
            filter_type=step_name,
            lowcut=parameters.get("lowcut"),
            highcut=parameters.get("highcut"),
            order=parameters.get("order", 4),
            zero_phase=parameters.get("zero_phase", True),
        )
    elif step_name == "notch":
        result = notch_filter(
            source,
            fs=fs,
            frequency=parameters.get("frequency", 50.0),
            quality_factor=parameters.get("quality_factor", 30.0),
            zero_phase=parameters.get("zero_phase", True),
        )
    elif step_name == "integrate":
        result = integrate_signal(source, fs)
    elif step_name == "differentiate":
        result = differentiate_signal(source, fs)
    elif step_name == "baseline_correction":
        result = detrend_signal(remove_mean(source), "linear")
    else:
        raise ValueError(f"Unsupported processing step: {step_name}")
    clone = channel.model_copy(deep=True)
    clone.processed_data = np.asarray(result, dtype=float)
    history = ProcessingStep(
        name=step_name,
        parameters=parameters,
        applied_to_channel=channel.metadata.trace_id,
        description=f"Applied {step_name}",
    )
    clone.processing_history.append(history)
    return clone


def visual_normalize(data: np.ndarray) -> np.ndarray:
    """Normalize for display only; this must never be saved as processed data."""

    arr = np.asarray(data, dtype=float)
    max_abs = np.nanmax(np.abs(arr)) if arr.size else 0.0
    if max_abs == 0:
        return arr.copy()
    return arr / max_abs
