"""Physical quantity and station enumerations."""

from __future__ import annotations

from enum import StrEnum


class PhysicalQuantity(StrEnum):
    """Physical quantity represented by a channel."""

    VELOCITY = "velocity"
    ACCELERATION = "acceleration"
    DISPLACEMENT = "displacement"
    COUNTS = "counts"
    UNKNOWN = "unknown"

    @property
    def si_unit(self) -> str:
        return {
            self.VELOCITY: "m/s",
            self.ACCELERATION: "m/s^2",
            self.DISPLACEMENT: "m",
            self.COUNTS: "counts",
            self.UNKNOWN: "",
        }[self]


class InstrumentType(StrEnum):
    """Known instrument profiles."""

    DAS03 = "DAS03"
    DAS04 = "DAS04"
    UNKNOWN = "unknown"


class ChannelOrientation(StrEnum):
    """Channel orientation metadata."""

    VERTICAL = "vertical"
    NORTH_SOUTH = "north-south"
    EAST_WEST = "east-west"
    RADIAL = "radial"
    TRANSVERSE = "transverse"
    UNKNOWN = "unknown"


class SensorType(StrEnum):
    """Sensor class metadata."""

    GEOPHONE = "geophone"
    MEMS = "mems"
    BROADBAND = "broadband"
    STRONG_MOTION = "strong_motion"
    UNKNOWN = "unknown"


class DataOrigin(StrEnum):
    """Origin of interpreted geophysical data."""

    RAASW = "raasw"
    MASW = "masw"
    DOWNHOLE = "downhole"
    CROSSHOLE = "crosshole"
    CORRELATION = "correlation"
    INTERPRETATION = "interpretation"
    MANUAL = "manual"


class SoilClassification(StrEnum):
    """Simple Vs30 soil class placeholder."""

    A = "A"
    B = "B"
    C = "C"
    D = "D"
    E = "E"
    F = "F"
    UNKNOWN = "unknown"
