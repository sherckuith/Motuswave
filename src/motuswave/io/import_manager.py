"""High-level import manager for files and projects."""

from __future__ import annotations

from pathlib import Path

from motuswave.core.models import ChannelData, MotusProject
from motuswave.io.mseed_reader import read_mseed_file


def import_files(paths: list[str | Path], project: MotusProject | None = None) -> tuple[MotusProject, list[ChannelData]]:
    """Import files into a project and return loaded channel data."""

    motus_project = project or MotusProject()
    imported: list[ChannelData] = []
    for path in paths:
        channels = read_mseed_file(path)
        for channel in channels:
            motus_project.upsert_station_channel(channel.metadata)
            motus_project.add_imported_file(path)
        imported.extend(channels)
    return motus_project, imported
