"""MiniSEED export helpers."""

from __future__ import annotations

from pathlib import Path

from obspy import Stream, Trace, UTCDateTime

from motuswave.core.models import ChannelData


def write_mseed(channels: list[ChannelData], path: str | Path) -> Path:
    """Write selected channels to a MiniSEED file."""

    stream = Stream()
    for channel in channels:
        md = channel.metadata
        stats = {
            "network": md.network,
            "station": md.station,
            "location": md.location,
            "channel": md.channel,
            "sampling_rate": md.sampling_rate,
        }
        if md.start_time:
            stats["starttime"] = UTCDateTime(md.start_time)
        stream += Trace(data=channel.active_data().astype("float32"), header=stats)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    stream.write(str(target), format="MSEED")
    return target
