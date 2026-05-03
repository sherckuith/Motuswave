"""Application configuration."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field


class AppConfig(BaseModel):
    """Runtime configuration for the desktop application."""

    recent_projects: list[str] = Field(default_factory=list)
    theme: str = "dark"
    time_axis_mode: str = "relative"
    default_project_dir: Path = Path.home()
    visual_downsample_points: int = 8000
