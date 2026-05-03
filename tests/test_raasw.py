from __future__ import annotations

import numpy as np

from motuswave.core.models import ShotRecord
from motuswave.processing.raasw import (
    compute_apparent_velocity,
    detect_shots_on_source,
    process_raasw_shot,
    process_receiver_point,
    quality_control_shots,
    rotate_ne_to_radial_transverse,
)


def test_raasw_basic_helpers_and_contracts() -> None:
    assert compute_apparent_velocity(30.0, 0.1) == 300.0
    radial, transverse = rotate_ne_to_radial_transverse(np.ones(3), np.zeros(3), 0.0)
    assert np.allclose(radial, 1.0)
    assert np.allclose(transverse, 0.0)
    accepted, rejected = quality_control_shots(
        [ShotRecord(shot_index=1, accepted=True), ShotRecord(shot_index=2, accepted=False)],
        {},
    )
    assert len(accepted) == 1
    assert len(rejected) == 1


def test_detect_shots_and_process_raasw_shot() -> None:
    fs = 100.0
    source = np.zeros(int(fs * 20))
    receiver = np.zeros_like(source)
    source[100] = 1.0
    source[600] = 1.0
    receiver[135] = 1.0
    receiver[635] = 1.0

    windows = detect_shots_on_source(source, fs, expected_shots=2, nominal_interval_s=5.0)
    shot = process_raasw_shot(source[:300], receiver[:300], 30.0, fs, {"max_lag_seconds": 1.0})

    assert len(windows) == 2
    assert abs(shot.travel_time_s - 0.35) <= 0.02
    assert shot.apparent_velocity_m_s is not None
    assert shot.apparent_velocity_m_s > 80


def test_process_receiver_point_summarizes_robust_velocity() -> None:
    fs = 100.0
    source = np.zeros(int(fs * 20))
    receiver = np.zeros_like(source)
    for idx in [100, 600, 1100]:
        source[idx] = 1.0
        receiver[idx + 30] = 1.0

    result = process_receiver_point(source, receiver, 30.0, 45.0, {"fs": fs, "expected_shots": 3, "nominal_interval_s": 5.0})

    assert len(result.shots) == 3
    assert result.robust_velocity_m_s is not None
    assert result.coefficient_of_variation is not None
