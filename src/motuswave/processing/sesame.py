"""Initial SESAME-style criteria evaluation for HVSR results."""

from __future__ import annotations

from motuswave.core.models import HVSRResult, SesameCriteriaResult


def evaluate_sesame_criteria(result: HVSRResult) -> SesameCriteriaResult:
    """Evaluate a small, transparent subset of SESAME-style HVSR checks.

    This is intentionally conservative: it is not a full SESAME 2004
    certification engine, but it records objective checks needed by the Fase 3
    workflow and report warnings.
    """

    criteria: dict[str, bool] = {}
    messages: list[str] = []
    peak = result.selected_peak
    freqs = result.frequencies_hz
    curve = result.hvsr_curve

    criteria["has_curve"] = len(freqs) > 2 and len(freqs) == len(curve)
    criteria["has_peak"] = peak is not None
    criteria["peak_amplitude_ge_2"] = bool(peak and peak.amplitude >= 2.0)
    criteria["peak_frequency_positive"] = bool(peak and peak.frequency_hz > 0)

    if not criteria["has_curve"]:
        messages.append("HVSR curve is missing or malformed.")
    if not criteria["has_peak"]:
        messages.append("No HVSR peak selected.")
    elif not criteria["peak_amplitude_ge_2"]:
        messages.append("Selected peak amplitude is below the common A0 >= 2 clarity threshold.")

    passed = all(criteria.values())
    if passed:
        messages.append("Initial SESAME-style checks passed; full SESAME 2004 review remains interpretive.")
    return SesameCriteriaResult(passed=passed, criteria=criteria, messages=messages)
