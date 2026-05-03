"""Tests de los modelos Pydantic del dominio."""
from motuswave.core.models import ChannelMetadata, Layer, MotusProject
from motuswave.core.units import InstrumentType


def test_motus_project_creation():
    p = MotusProject()
    assert len(p.stations) == 0

def test_station_add_and_get():
    p = MotusProject()
    ch_meta = ChannelMetadata(station_id="R2442", instrument_type=InstrumentType.DAS03)
    p.upsert_station_channel(ch_meta)
    assert len(p.stations) == 1
    assert p.stations[0].id == "R2442"

def test_channel_seed_id():
    meta = ChannelMetadata(
        station_id="R2442",
        channel="EHZ",
        network="AM",
        location="00",
        station="R2442"
    )
    assert meta.trace_id == "AM.R2442.00.EHZ"

def test_vs_layer_thickness():
    layer = Layer(thickness_m=10.0, vs_m_s=300.0)
    assert abs(layer.thickness_m - 10.0) < 1e-9
