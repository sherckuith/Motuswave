"""Active survey helpers reserved for RAASW setup workflows."""

from __future__ import annotations

from motuswave.core.models import RadialSurvey


def validate_radial_survey_definition(survey: RadialSurvey) -> None:
    """Validate minimum RAASW survey metadata before future processing."""

    if len(survey.receiver_points) < 1:
        raise ValueError("A radial survey requires at least one receiver point.")
