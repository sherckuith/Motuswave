from __future__ import annotations

from pathlib import Path

from motuswave.core.models import ChannelMetadata, MotusProject, ProcessingStep
from motuswave.core.project import load_project, save_project
from motuswave.core.units import InstrumentType, PhysicalQuantity


def test_save_and_load_motus_project_preserves_metadata(tmp_path: Path) -> None:
    project = MotusProject()
    project.metadata.project_name = "Pedernales Test"
    project.imported_files.append("/data/example.mseed")
    project.processing_history.append(ProcessingStep(name="detrend", applied_to_channel="AM.R2442.00.EHZ"))
    project.synchronization_results.append({"lag_ms": 12.5, "correlation_score": 0.9})
    project.upsert_station_channel(
        ChannelMetadata(
            network="AM",
            station="R2442",
            location="00",
            channel="EHZ",
            instrument_type=InstrumentType.DAS03,
            physical_quantity=PhysicalQuantity.VELOCITY,
            unit="m/s",
        )
    )

    path = save_project(project, tmp_path / "project.motus")
    loaded = load_project(path)

    assert path.exists()
    assert loaded.metadata.project_name == "Pedernales Test"
    assert loaded.imported_files == ["/data/example.mseed"]
    assert loaded.stations[0].channels[0].trace_id == "AM.R2442.00.EHZ"
    assert loaded.synchronization_results[0]["lag_ms"] == 12.5
    assert loaded.hvsr_results == []
    assert loaded.raasw_surveys == []
