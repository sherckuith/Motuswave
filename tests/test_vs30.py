from __future__ import annotations

from motuswave.core.models import Layer
from motuswave.processing.vs30 import calculate_vs30, clip_layers_to_30m


def test_clip_layers_to_30m_truncates_last_layer() -> None:
    layers = [Layer(thickness_m=10, vs_m_s=200), Layer(thickness_m=50, vs_m_s=400)]

    clipped = clip_layers_to_30m(layers)

    assert [layer.thickness_m for layer in clipped] == [10, 20]


def test_calculate_vs30_uses_harmonic_average() -> None:
    layers = [Layer(thickness_m=10, vs_m_s=200), Layer(thickness_m=20, vs_m_s=400)]

    vs30 = calculate_vs30(layers)

    assert abs(vs30 - 300.0) < 1e-9
