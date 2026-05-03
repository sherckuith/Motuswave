from __future__ import annotations

import numpy as np

from motuswave.processing.konno_ohmachi import konno_ohmachi_smoothing


def test_konno_ohmachi_stub_returns_copy_for_now() -> None:
    spectrum = np.array([1.0, 2.0, 3.0])

    smoothed = konno_ohmachi_smoothing(np.array([1.0, 2.0, 3.0]), spectrum)

    assert smoothed.shape == spectrum.shape
    assert np.isfinite(smoothed).all()
    assert smoothed is not spectrum
