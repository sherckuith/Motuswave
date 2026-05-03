"""Editable station profiles for DAS03 and DAS04 imports."""

from __future__ import annotations

from dataclasses import dataclass

from motuswave.core.constants import (
    EXPECTED_CHANNELS_DAS03,
    EXPECTED_CHANNELS_DAS04,
    FACTOR_EHZ_M_PER_S,
    FACTOR_EN_M_PER_S2,
    NOMINAL_SAMPLING_RATE_HZ,
)
from motuswave.core.models import ChannelMetadata
from motuswave.core.units import ChannelOrientation, InstrumentType, PhysicalQuantity, SensorType


@dataclass(frozen=True)
class ChannelProfile:
    """Default editable metadata for a known station channel."""

    orientation: ChannelOrientation
    physical_quantity: PhysicalQuantity
    unit: str
    conversion_factor: float
    sensor_type: SensorType
    geophone_frequency_hz: float | None = None
    notes: str = ""


DAS03_CHANNEL_PROFILES: dict[str, ChannelProfile] = {
    "EHZ": ChannelProfile(
        ChannelOrientation.VERTICAL,
        PhysicalQuantity.VELOCITY,
        "m/s",
        FACTOR_EHZ_M_PER_S,
        SensorType.GEOPHONE,
        4.5,
        "DAS03 vertical channel; confirm geophone frequency and units.",
    ),
    "EHN": ChannelProfile(
        ChannelOrientation.NORTH_SOUTH,
        PhysicalQuantity.ACCELERATION,
        "m/s^2",
        FACTOR_EN_M_PER_S2,
        SensorType.MEMS,
        None,
        "DAS03 N/S horizontal channel; verify physical quantity for the deployment.",
    ),
    "EHE": ChannelProfile(
        ChannelOrientation.EAST_WEST,
        PhysicalQuantity.ACCELERATION,
        "m/s^2",
        FACTOR_EN_M_PER_S2,
        SensorType.MEMS,
        None,
        "DAS03 E/W horizontal channel; verify physical quantity for the deployment.",
    ),
}

DAS04_CHANNEL_PROFILES: dict[str, ChannelProfile] = {
    "EHZ": ChannelProfile(
        ChannelOrientation.VERTICAL,
        PhysicalQuantity.VELOCITY,
        "m/s",
        FACTOR_EHZ_M_PER_S,
        SensorType.GEOPHONE,
        4.5,
        "DAS04 geophone/reference channel; confirm role before analysis.",
    ),
    "ENZ": ChannelProfile(
        ChannelOrientation.VERTICAL,
        PhysicalQuantity.ACCELERATION,
        "m/s^2",
        FACTOR_EN_M_PER_S2,
        SensorType.MEMS,
        None,
        "DAS04 vertical acceleration channel; confirm orientation.",
    ),
    "ENN": ChannelProfile(
        ChannelOrientation.NORTH_SOUTH,
        PhysicalQuantity.ACCELERATION,
        "m/s^2",
        FACTOR_EN_M_PER_S2,
        SensorType.MEMS,
        None,
        "DAS04 N/S acceleration channel.",
    ),
    "ENE": ChannelProfile(
        ChannelOrientation.EAST_WEST,
        PhysicalQuantity.ACCELERATION,
        "m/s^2",
        FACTOR_EN_M_PER_S2,
        SensorType.MEMS,
        None,
        "DAS04 E/W acceleration channel.",
    ),
}


def infer_instrument_type(station: str, channels: set[str]) -> InstrumentType:
    """Infer a likely instrument type from station code and channel set."""

    upper_station = station.upper()
    if upper_station.startswith("R2442") or channels.issubset(set(EXPECTED_CHANNELS_DAS03)):
        return InstrumentType.DAS03
    if upper_station.startswith("REAEC") or channels.intersection(set(EXPECTED_CHANNELS_DAS04)) == channels:
        return InstrumentType.DAS04
    return InstrumentType.UNKNOWN


def profile_for_channel(instrument_type: InstrumentType, channel: str) -> ChannelProfile:
    """Return editable profile defaults for a channel."""

    if instrument_type == InstrumentType.DAS03:
        return DAS03_CHANNEL_PROFILES.get(channel, _unknown_profile())
    if instrument_type == InstrumentType.DAS04:
        return DAS04_CHANNEL_PROFILES.get(channel, _unknown_profile())
    return _unknown_profile()


def apply_profile_defaults(metadata: ChannelMetadata, channels_in_file: set[str]) -> ChannelMetadata:
    """Fill metadata defaults without making irreversible assumptions."""

    instrument_type = infer_instrument_type(metadata.station, channels_in_file)
    profile = profile_for_channel(instrument_type, metadata.channel)
    metadata.station_id = metadata.station
    metadata.instrument_type = instrument_type
    metadata.orientation = profile.orientation
    metadata.physical_quantity = profile.physical_quantity
    metadata.unit = profile.unit
    metadata.conversion_factor = profile.conversion_factor
    metadata.sensor_type = profile.sensor_type
    metadata.geophone_frequency_hz = profile.geophone_frequency_hz
    metadata.notes = profile.notes
    if metadata.sampling_rate is None:
        metadata.sampling_rate = NOMINAL_SAMPLING_RATE_HZ
    return metadata


def _unknown_profile() -> ChannelProfile:
    return ChannelProfile(
        ChannelOrientation.UNKNOWN,
        PhysicalQuantity.UNKNOWN,
        "",
        1.0,
        SensorType.UNKNOWN,
        None,
        "Unknown profile; metadata must be reviewed manually.",
    )
