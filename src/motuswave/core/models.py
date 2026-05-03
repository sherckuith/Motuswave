"""Pydantic data models for MotusWave projects and scientific results."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, field_validator

from motuswave.core.units import (
    ChannelOrientation,
    DataOrigin,
    InstrumentType,
    PhysicalQuantity,
    SensorType,
    SoilClassification,
)


class Coordinates(BaseModel):
    """Optional geographic or local coordinates for a station or receiver point."""

    latitude: float | None = None
    longitude: float | None = None
    elevation_m: float | None = None
    x_m: float | None = None
    y_m: float | None = None


class ChannelMetadata(BaseModel):
    """Editable metadata for one seismic channel."""

    station_id: str = ""
    instrument_type: InstrumentType = InstrumentType.UNKNOWN
    network: str = ""
    station: str = ""
    location: str = ""
    channel: str = ""
    orientation: ChannelOrientation = ChannelOrientation.UNKNOWN
    physical_quantity: PhysicalQuantity = PhysicalQuantity.UNKNOWN
    unit: str = ""
    conversion_factor: float = 1.0
    sensor_type: SensorType = SensorType.UNKNOWN
    geophone_frequency_hz: float | None = None
    sampling_rate: float | None = None
    start_time: str | None = None
    end_time: str | None = None
    coordinates: Coordinates | None = None
    notes: str = ""

    @property
    def trace_id(self) -> str:
        """Return network.station.location.channel."""

        parts = [self.network, self.station, self.location, self.channel]
        return ".".join(part or "" for part in parts)


class Station(BaseModel):
    """A seismic station containing one or more channels."""

    id: str
    name: str = ""
    instrument_type: InstrumentType = InstrumentType.UNKNOWN
    channels: list[ChannelMetadata] = Field(default_factory=list)
    coordinates: Coordinates | None = None
    notes: str = ""


class ProcessingStep(BaseModel):
    """One non-destructive processing operation applied to a channel."""

    name: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    applied_to_channel: str = ""
    description: str = ""


class ChannelData(BaseModel):
    """In-memory waveform data with immutable original samples and derived processed samples."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    metadata: ChannelMetadata
    data: np.ndarray
    times: np.ndarray
    original_file_path: str
    processing_history: list[ProcessingStep] = Field(default_factory=list)
    processed_data: np.ndarray | None = None

    @field_validator("data", "times", mode="before")
    @classmethod
    def _as_array(cls, value: Any) -> np.ndarray:
        return np.asarray(value)

    def active_data(self) -> np.ndarray:
        """Return processed data when available, otherwise original samples."""

        return self.processed_data if self.processed_data is not None else self.data


class ProjectMetadata(BaseModel):
    """Administrative metadata for a MotusWave project."""

    project_name: str = "Untitled MotusWave Project"
    client: str = ""
    location: str = ""
    date: str = Field(default_factory=lambda: datetime.utcnow().date().isoformat())
    responsible_engineer: str = ""
    notes: str = ""


class MotusProject(BaseModel):
    """Serializable project state saved inside a `.motus` archive."""

    metadata: ProjectMetadata = Field(default_factory=ProjectMetadata)
    stations: list[Station] = Field(default_factory=list)
    imported_files: list[str] = Field(default_factory=list)
    selected_windows: list[dict[str, Any]] = Field(default_factory=list)
    processing_history: list[ProcessingStep] = Field(default_factory=list)
    synchronization_results: list[dict[str, Any]] = Field(default_factory=list)
    hvsr_results: list[dict[str, Any]] = Field(default_factory=list)
    raasw_surveys: list[dict[str, Any]] = Field(default_factory=list)
    vs_profiles: list[dict[str, Any]] = Field(default_factory=list)
    reports: list[dict[str, Any]] = Field(default_factory=list)
    visual_settings: dict[str, Any] = Field(default_factory=dict)

    def upsert_station_channel(self, metadata: ChannelMetadata) -> None:
        """Insert or replace a channel in the matching station."""

        station_id = metadata.station or metadata.station_id or "unknown"
        station = next((item for item in self.stations if item.id == station_id), None)
        if station is None:
            station = Station(
                id=station_id,
                name=station_id,
                instrument_type=metadata.instrument_type,
            )
            self.stations.append(station)
        station.instrument_type = metadata.instrument_type
        channel_id = metadata.trace_id
        station.channels = [ch for ch in station.channels if ch.trace_id != channel_id]
        station.channels.append(metadata)

    def add_imported_file(self, path: str | Path) -> None:
        """Add an imported file path without duplicating it."""

        normalized = str(path)
        if normalized not in self.imported_files:
            self.imported_files.append(normalized)


class PeakCandidate(BaseModel):
    """Future HVSR peak candidate selected from an H/V curve."""

    frequency_hz: float
    period_s: float
    amplitude: float
    confidence: float | None = None
    notes: str = ""


class SesameCriteriaResult(BaseModel):
    """Future SESAME-style quality evaluation for HVSR curves."""

    passed: bool
    criteria: dict[str, bool] = Field(default_factory=dict)
    messages: list[str] = Field(default_factory=list)


class HVSRResult(BaseModel):
    """Future full HVSR/Nakamura result, including curves, uncertainty and selected peak."""

    station_id: str
    frequencies_hz: list[float] = Field(default_factory=list)
    hvsr_curve: list[float] = Field(default_factory=list)
    std_curve: list[float] = Field(default_factory=list)
    selected_peak: PeakCandidate | None = None
    sesame: SesameCriteriaResult | None = None


class ReceiverPoint(BaseModel):
    """Future RAASW receiver point metadata for the mobile triaxial station."""

    id: str
    distance_m: float
    azimuth_deg: float
    coordinates: Coordinates | None = None
    surface_type: str = ""
    notes: str = ""


class ShotRecord(BaseModel):
    """Future RAASW per-shot measurement and quality-control state."""

    shot_index: int
    source_time_s: float | None = None
    receiver_arrival_s: float | None = None
    travel_time_s: float | None = None
    apparent_velocity_m_s: float | None = None
    correlation_score: float | None = None
    accepted: bool = True
    rejection_reason: str = ""


class ReceiverPointResult(BaseModel):
    """Future robust RAASW summary for one receiver point."""

    point_id: str
    shots: list[ShotRecord] = Field(default_factory=list)
    robust_velocity_m_s: float | None = None
    std_m_s: float | None = None
    coefficient_of_variation: float | None = None


class RadialSurvey(BaseModel):
    """Future RAASW survey definition with fixed source and radial receiver points."""

    id: str
    source_station_id: str
    receiver_station_id: str
    receiver_points: list[ReceiverPoint] = Field(default_factory=list)
    expected_shots_per_point: int = 10
    nominal_interval_s: float = 15.0


class RadialSurveyResult(BaseModel):
    """Future RAASW processed survey result with point summaries and polar products."""

    survey_id: str
    point_results: list[ReceiverPointResult] = Field(default_factory=list)
    interpretation_notes: str = ""


class Layer(BaseModel):
    """A Vs layer used for the basic Vs30 calculation."""

    thickness_m: float
    vs_m_s: float
    origin: DataOrigin = DataOrigin.INTERPRETATION
    notes: str = ""


class LayerModel(BaseModel):
    """A one-dimensional interpreted shear-wave velocity model."""

    layers: list[Layer] = Field(default_factory=list)
    notes: str = ""


class Vs30Result(BaseModel):
    """Vs30 output computed from the first 30 m of a layer model."""

    vs30_m_s: float
    soil_class: SoilClassification = SoilClassification.UNKNOWN
    clipped_layers: list[Layer] = Field(default_factory=list)
