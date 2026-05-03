"""Custom exception hierarchy."""

from __future__ import annotations


class MotusWaveError(Exception):
    """Base exception for MotusWave errors."""


class ImportError(MotusWaveError):
    """Raised when a seismic file cannot be imported."""


class ProjectFormatError(MotusWaveError):
    """Raised when a .motus project archive is invalid."""


class ProcessingError(MotusWaveError):
    """Raised when a signal processing operation fails."""
