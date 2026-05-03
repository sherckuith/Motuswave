from __future__ import annotations

from pathlib import Path

from motuswave.core.models import MotusProject
from motuswave.reports.pdf_report import build_pdf_report


def test_build_pdf_report_creates_file(tmp_path: Path) -> None:
    project = MotusProject()
    project.metadata.project_name = "Informe de prueba"
    target = tmp_path / "report.pdf"

    output = build_pdf_report(project, target)

    assert output == target
    assert target.exists()
    assert target.stat().st_size > 1000
