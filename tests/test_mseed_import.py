from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from obspy import Stream, Trace, UTCDateTime

from motuswave.core.units import InstrumentType
from motuswave.io.mseed_reader import read_mseed_file, summarize_mseed_file


def _write_synthetic_mseed(path: Path) -> None:
    stream = Stream()
    for channel in ["EHZ", "EHN", "EHE"]:
        data = (np.sin(np.linspace(0, 10, 1000)) * 100).astype(np.float32)
        stream += Trace(
            data=data,
            header={
                "network": "AM",
                "station": "R2442",
                "location": "00",
                "channel": channel,
                "sampling_rate": 100.0,
                "starttime": UTCDateTime("2026-05-01T00:00:00"),
            },
        )
    stream.write(str(path), format="MSEED")


def test_read_synthetic_mseed_extracts_metadata(tmp_path: Path) -> None:
    path = tmp_path / "synthetic.mseed"
    _write_synthetic_mseed(path)

    channels = read_mseed_file(path)

    assert len(channels) == 3
    assert channels[0].metadata.network == "AM"
    assert channels[0].metadata.station == "R2442"
    assert channels[0].metadata.instrument_type == InstrumentType.DAS03
    assert channels[0].metadata.sampling_rate == 100.0
    assert channels[0].data.shape == channels[0].times.shape


def test_read_extensionless_mseed_uses_obspy_not_suffix(tmp_path: Path) -> None:
    path = tmp_path / "AM.R2442.00.EHZ.D.2026.121"
    _write_synthetic_mseed(path)

    summary = summarize_mseed_file(path)

    assert len(summary) == 3
    assert summary[0]["id"].startswith("AM.R2442.00.")


@pytest.mark.parametrize(
    "real_path",
    [
        "/Users/Rattio/Documents/New project/HVSR/DAS03/mseed DAS03/R2442_005452_123.mseed",
        "/Users/Rattio/Documents/New project/HVSR/DAS04/mseed DAS04/REAEC_212023_121.mseed",
        "/Users/Rattio/Documents/New project/HVSR/DAS03/RAW mseed Shake 3D/AM.R2442.00.EHE.D.2026.121",
        "/Users/Rattio/Documents/New project/HVSR/DAS04/RAW mseed Shake 4D/AM.REAEC.00.ENZ.D.2026.121",
    ],
)
def test_real_workspace_files_if_present(real_path: str) -> None:
    path = Path(real_path)
    if not path.exists():
        pytest.skip(f"Real file not present: {path}")

    channels = read_mseed_file(path)

    assert channels
    assert channels[0].metadata.sampling_rate is not None
    assert channels[0].data.size > 0
