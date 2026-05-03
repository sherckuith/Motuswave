"""Tests del pipeline de preprocesamiento."""
import numpy as np

from motuswave.core.models import ChannelData, ChannelMetadata
from motuswave.processing.preprocessing import apply_processing_step


def sine(freq=5.0, n=1000, fs=100.0):
    t = np.arange(n) / fs
    return np.sin(2 * np.pi * freq * t)

def test_apply_processing_step_remove_mean():
    data = sine() + 5.0
    meta = ChannelMetadata(sampling_rate=100.0)
    ch = ChannelData(metadata=meta, data=data, times=np.arange(1000)/100.0, original_file_path="")
    result = apply_processing_step(ch, "remove_mean")
    assert abs(np.mean(result.active_data())) < 0.01

def test_apply_processing_step_bandpass():
    data = sine()
    meta = ChannelMetadata(sampling_rate=100.0)
    ch = ChannelData(metadata=meta, data=data, times=np.arange(1000)/100.0, original_file_path="")
    result = apply_processing_step(ch, "bandpass", lowcut=1.0, highcut=40.0)
    assert len(result.active_data()) == len(data)
