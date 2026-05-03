"""Tests de perfiles de estación."""
from motuswave.core.models import ChannelMetadata
from motuswave.core.units import InstrumentType, PhysicalQuantity, SensorType
from motuswave.io.station_profiles import (
    apply_profile_defaults,
    infer_instrument_type,
    profile_for_channel,
)


def test_das03_ehz_is_velocity():
    prof = profile_for_channel(InstrumentType.DAS03, "EHZ")
    assert prof is not None
    assert prof.physical_quantity == PhysicalQuantity.VELOCITY
    assert prof.sensor_type == SensorType.GEOPHONE

def test_das04_enz_conversion():
    prof = profile_for_channel(InstrumentType.DAS04, "ENZ")
    assert abs(prof.conversion_factor - 427_218.0) < 1.0

def test_guess_das03():
    result = infer_instrument_type("R2442", {"EHZ", "EHN", "EHE"})
    assert result == InstrumentType.DAS03

def test_apply_profile_defaults():
    meta = ChannelMetadata(station="R2442", channel="EHZ")
    meta = apply_profile_defaults(meta, {"EHZ", "EHN", "EHE"})
    assert meta.instrument_type == InstrumentType.DAS03
