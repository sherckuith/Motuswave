"""MiniSEED import through ObsPy, independent of file extension."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from obspy import read

from motuswave.core.exceptions import ImportError as MotusImportError
from motuswave.core.models import ChannelData, ChannelMetadata
from motuswave.io.station_profiles import apply_profile_defaults


def read_mseed_file(path: str | Path) -> list[ChannelData]:
    """Read a MiniSEED file or extensionless MiniSEED RAW file with ObsPy."""

    source = Path(path)
    try:
        stream = read(str(source))
        # Merge fragmented traces using linear interpolation to prevent filter explosions on NaNs
        stream.merge(method=1, fill_value='interpolate')
    except Exception as exc:  # ObsPy raises several format-specific exceptions.
        raise MotusImportError(f"Could not read MiniSEED file: {source}") from exc
    channels_in_file = {str(trace.stats.channel) for trace in stream}
    channel_data: list[ChannelData] = []
    for trace in stream:
        fs = float(trace.stats.sampling_rate)
        npts = int(trace.stats.npts)
        times = np.arange(npts, dtype=float) / fs
        metadata = ChannelMetadata(
            network=str(trace.stats.network or ""),
            station=str(trace.stats.station or ""),
            location=str(trace.stats.location or ""),
            channel=str(trace.stats.channel or ""),
            sampling_rate=fs,
            start_time=str(trace.stats.starttime),
            end_time=str(trace.stats.endtime),
        )
        metadata = apply_profile_defaults(metadata, channels_in_file)
        channel_data.append(
            ChannelData(
                metadata=metadata,
                data=np.asarray(trace.data, dtype=float).copy(),
                times=times,
                original_file_path=str(source),
            )
        )

    # Sort channels: EHZ (0), ENE/EHE (1), ENN/EHN (2), ENZ (3)
    order_map = {"EHZ": 0, "EHE": 1, "ENE": 1, "EHN": 2, "ENN": 2, "ENZ": 3}
    channel_data.sort(key=lambda ch: order_map.get(ch.metadata.channel, 99))

    return channel_data


def summarize_mseed_file(path: str | Path) -> list[dict[str, object]]:
    """Return lightweight trace summaries for import dialogs and smoke checks."""

    return [
        {
            "id": item.metadata.trace_id,
            "sampling_rate": item.metadata.sampling_rate,
            "samples": int(item.data.size),
            "start_time": item.metadata.start_time,
            "end_time": item.metadata.end_time,
        }
        for item in read_mseed_file(path)
    ]
