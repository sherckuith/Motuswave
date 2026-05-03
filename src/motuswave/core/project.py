"""Save and load MotusWave `.motus` project archives."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path
from typing import Any

from motuswave.core.constants import (
    APP_VERSION,
    MOTUS_FORMAT_VERSION,
    MOTUS_MANIFEST_JSON,
    MOTUS_PROJECT_JSON,
)
from motuswave.core.exceptions import ProjectFormatError
from motuswave.core.models import MotusProject


def build_manifest() -> dict[str, Any]:
    """Return the archive manifest for a saved project."""

    return {
        "format": "motuswave-project",
        "format_version": MOTUS_FORMAT_VERSION,
        "app_version": APP_VERSION,
    }


def save_project(project: MotusProject, path: str | Path) -> Path:
    """Save project state to a standard ZIP-based `.motus` archive."""

    target = Path(path)
    if target.suffix != ".motus":
        target = target.with_suffix(".motus")
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(MOTUS_MANIFEST_JSON, json.dumps(build_manifest(), indent=2))
        zf.writestr(
            MOTUS_PROJECT_JSON,
            json.dumps(project.model_dump(mode="json"), indent=2, ensure_ascii=False),
        )
    return target


def load_project(path: str | Path) -> MotusProject:
    """Load a MotusProject from a `.motus` archive."""

    source = Path(path)
    try:
        with zipfile.ZipFile(source, "r") as zf:
            names = set(zf.namelist())
            if MOTUS_MANIFEST_JSON not in names or MOTUS_PROJECT_JSON not in names:
                raise ProjectFormatError(f"Missing manifest or project JSON in {source}")
            manifest = json.loads(zf.read(MOTUS_MANIFEST_JSON).decode("utf-8"))
            if manifest.get("format") != "motuswave-project":
                raise ProjectFormatError(f"Unsupported project format in {source}")
            payload = json.loads(zf.read(MOTUS_PROJECT_JSON).decode("utf-8"))
    except zipfile.BadZipFile as exc:
        raise ProjectFormatError(f"Invalid .motus archive: {source}") from exc
    return MotusProject.model_validate(payload)
