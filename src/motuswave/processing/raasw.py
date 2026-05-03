"""RAASW processing helpers for Fase 4."""

from __future__ import annotations

import numpy as np
from scipy import signal

from motuswave.core.models import RadialSurvey, RadialSurveyResult, ReceiverPointResult, ShotRecord
from motuswave.processing.synchronization import estimate_lag_cross_correlation


def detect_shots_on_source(
    source_signal: np.ndarray,
    fs: float,
    expected_shots: int = 10,
    nominal_interval_s: float = 15.0,
    config: dict | None = None,
) -> list[tuple[float, float]]:
    """Detect source impact windows on the fixed DAS04 reference channel."""

    cfg = config or {}
    data = np.nan_to_num(np.asarray(source_signal, dtype=float), nan=0.0)
    if fs <= 0:
        raise ValueError("fs must be positive")
    min_distance = int(round(float(cfg.get("min_interval_s", nominal_interval_s * 0.5)) * fs))
    threshold = float(cfg.get("threshold_sigma", 5.0))
    envelope = np.abs(data - np.median(data))
    level = np.median(envelope) + threshold * (np.median(np.abs(envelope - np.median(envelope))) + 1e-12)
    peaks, _ = signal.find_peaks(envelope, height=level, distance=max(1, min_distance))
    if peaks.size < expected_shots:
        peaks = np.argsort(envelope)[-expected_shots:]
        peaks = np.sort(peaks)
    else:
        peaks = peaks[:expected_shots]
    pre_s = float(cfg.get("pre_window_s", 0.25))
    post_s = float(cfg.get("post_window_s", min(2.0, nominal_interval_s * 0.4)))
    windows: list[tuple[float, float]] = []
    for peak in peaks:
        start = max(0, int(peak - pre_s * fs))
        stop = min(data.size, int(peak + post_s * fs))
        windows.append((start / fs, stop / fs))
    return windows


def process_raasw_shot(
    source_signal: np.ndarray,
    receiver_signal: np.ndarray,
    distance_m: float,
    fs: float,
    config: dict,
) -> ShotRecord:
    """Process one RAASW shot using source/receiver cross-correlation."""

    max_lag = float(config.get("max_lag_seconds", 2.0))
    lag_s, score = estimate_lag_cross_correlation(source_signal, receiver_signal, fs, max_lag)
    accepted = lag_s > 0 and score >= float(config.get("min_correlation_score", 0.2))
    velocity = compute_apparent_velocity(distance_m, lag_s) if lag_s > 0 else None
    return ShotRecord(
        shot_index=int(config.get("shot_index", 0)),
        source_time_s=float(config.get("source_time_s", 0.0)),
        receiver_arrival_s=float(config.get("source_time_s", 0.0)) + lag_s if lag_s > 0 else None,
        travel_time_s=lag_s if lag_s > 0 else None,
        apparent_velocity_m_s=velocity,
        correlation_score=score,
        accepted=accepted,
        rejection_reason="" if accepted else "Non-positive lag or low correlation score.",
    )


def process_receiver_point(
    source_record: object,
    receiver_record: object,
    distance_m: float,
    azimuth_deg: float,
    config: dict,
) -> ReceiverPointResult:
    """Process all detected shots for one receiver point."""

    fs = float(config["fs"])
    source = np.asarray(source_record, dtype=float)
    receiver = np.asarray(receiver_record, dtype=float)
    expected = int(config.get("expected_shots", 10))
    nominal_interval = float(config.get("nominal_interval_s", 15.0))
    windows = detect_shots_on_source(source, fs, expected, nominal_interval, config)
    shots: list[ShotRecord] = []
    for idx, (start_s, stop_s) in enumerate(windows, start=1):
        start = int(round(start_s * fs))
        stop = int(round(stop_s * fs))
        shot = process_raasw_shot(
            source[start:stop],
            receiver[start:stop],
            distance_m,
            fs,
            {**config, "shot_index": idx, "source_time_s": start_s},
        )
        shots.append(shot)
    accepted, _ = quality_control_shots(shots, config)
    velocities = np.array([shot.apparent_velocity_m_s for shot in accepted if shot.apparent_velocity_m_s], dtype=float)
    robust = float(np.median(velocities)) if velocities.size else None
    std = float(np.std(velocities, ddof=1)) if velocities.size > 1 else 0.0 if velocities.size == 1 else None
    cov = float(std / robust) if robust and std is not None else None
    return ReceiverPointResult(
        point_id=str(config.get("point_id", f"az{azimuth_deg:g}_d{distance_m:g}")),
        shots=shots,
        robust_velocity_m_s=robust,
        std_m_s=std,
        coefficient_of_variation=cov,
    )


def process_radial_survey(radial_survey: RadialSurvey, config: dict) -> RadialSurveyResult:
    """Build a survey result container from precomputed point results in config."""

    point_results = config.get("point_results", [])
    return RadialSurveyResult(
        survey_id=radial_survey.id,
        point_results=point_results,
        interpretation_notes=(
            "RAASW result is radial/sequential and should be interpreted as apparent "
            "radial velocity unless locally calibrated with complementary methods."
        ),
    )


def rotate_ne_to_radial_transverse(
    n_signal: np.ndarray,
    e_signal: np.ndarray,
    azimuth_deg: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Rotate N/E components to radial/transverse components for a receiver azimuth."""

    azimuth_rad = np.deg2rad(azimuth_deg)
    n = np.asarray(n_signal, dtype=float)
    e = np.asarray(e_signal, dtype=float)
    radial = n * np.cos(azimuth_rad) + e * np.sin(azimuth_rad)
    transverse = -n * np.sin(azimuth_rad) + e * np.cos(azimuth_rad)
    return radial, transverse


def compute_apparent_velocity(distance_m: float, delta_t_s: float) -> float:
    """Compute apparent velocity as distance divided by travel time."""

    if distance_m <= 0 or delta_t_s <= 0:
        raise ValueError("distance_m and delta_t_s must be positive")
    return distance_m / delta_t_s


def quality_control_shots(shots: list[ShotRecord], config: dict) -> tuple[list[ShotRecord], list[ShotRecord]]:
    """Future RAASW shot QC; currently partitions by existing accepted flag."""

    accepted = [shot for shot in shots if shot.accepted]
    rejected = [shot for shot in shots if not shot.accepted]
    return accepted, rejected
