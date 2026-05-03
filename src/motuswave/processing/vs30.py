"""Basic Vs30 calculations for interpreted layer models."""

from __future__ import annotations

from motuswave.core.constants import VS30_DEPTH_M
from motuswave.core.models import Layer, Vs30Result
from motuswave.core.units import SoilClassification


def clip_layers_to_30m(layers: list[Layer], target_depth_m: float = VS30_DEPTH_M) -> list[Layer]:
    """Clip a layer model so the returned layers cover exactly the first 30 m."""

    clipped: list[Layer] = []
    depth = 0.0
    for layer in layers:
        if layer.thickness_m <= 0 or layer.vs_m_s <= 0:
            raise ValueError("Layer thickness and Vs must be positive")
        remaining = target_depth_m - depth
        if remaining <= 0:
            break
        thickness = min(layer.thickness_m, remaining)
        clipped.append(layer.model_copy(update={"thickness_m": thickness}))
        depth += thickness
    if abs(depth - target_depth_m) > 1e-9:
        raise ValueError("Layer model does not cover the first 30 m")
    return clipped


def calculate_vs30(layers: list[Layer]) -> float:
    """Calculate Vs30 as 30 / sum(h_i / Vs_i)."""

    clipped = clip_layers_to_30m(layers)
    travel_time = sum(layer.thickness_m / layer.vs_m_s for layer in clipped)
    return VS30_DEPTH_M / travel_time


def classify_soil_vs30(vs30: float, standard: str = "NEC") -> SoilClassification:
    """Return a simple NEHRP-like class until a complete NEC table is encoded."""

    if vs30 > 1500:
        return SoilClassification.A
    if vs30 > 760:
        return SoilClassification.B
    if vs30 > 360:
        return SoilClassification.C
    if vs30 > 180:
        return SoilClassification.D
    if vs30 > 0:
        return SoilClassification.E
    return SoilClassification.UNKNOWN


def estimate_bedrock_depth_from_hvsr(f0: float, vs_avg: float) -> float:
    """Estimate impedance contrast depth using H = Vs / (4 f0)."""

    if f0 <= 0 or vs_avg <= 0:
        raise ValueError("f0 and vs_avg must be positive")
    return vs_avg / (4.0 * f0)


def build_vs30_result(layers: list[Layer]) -> Vs30Result:
    """Compute Vs30 and return the result object."""

    clipped = clip_layers_to_30m(layers)
    vs30 = calculate_vs30(clipped)
    return Vs30Result(vs30_m_s=vs30, soil_class=classify_soil_vs30(vs30), clipped_layers=clipped)
