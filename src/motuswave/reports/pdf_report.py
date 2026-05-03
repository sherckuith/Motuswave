"""Basic PDF report generation for MotusWave projects."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from motuswave.core.models import MotusProject
from motuswave.reports.templates import DEFAULT_REPORT_SECTIONS


def build_pdf_report(project: MotusProject, output_path: str | Path, sections: list[str] | None = None) -> Path:
    """Create a first-pass technical PDF report from project metadata."""

    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(target), pagesize=A4, title=project.metadata.project_name)
    story = [
        Paragraph("MotusWave Desktop", styles["Title"]),
        Paragraph(project.metadata.project_name, styles["Heading1"]),
        Spacer(1, 12),
        Paragraph(f"Cliente: {project.metadata.client or 'No especificado'}", styles["Normal"]),
        Paragraph(f"Ubicación: {project.metadata.location or 'No especificada'}", styles["Normal"]),
        Paragraph(f"Fecha: {project.metadata.date}", styles["Normal"]),
        Paragraph(f"Responsable: {project.metadata.responsible_engineer or 'No especificado'}", styles["Normal"]),
        Spacer(1, 18),
    ]
    for section in sections or DEFAULT_REPORT_SECTIONS:
        story.append(Paragraph(section, styles["Heading2"]))
        story.append(
            Paragraph(
                "Sección reservada para resultados trazables de MotusWave. "
                "Las estimaciones interpretativas deben reportarse con su origen, "
                "control de calidad y limitaciones.",
                styles["BodyText"],
            )
        )
        story.append(Spacer(1, 10))
    story.append(Paragraph("Advertencia RAASW", styles["Heading2"]))
    story.append(
        Paragraph(
            "RAASW es una metodología activa radial/secuencial con fuente/referencia fija "
            "y receptor móvil. No sustituye automáticamente a MASW multicanal convencional "
            "sin calibración local o integración con métodos complementarios.",
            styles["BodyText"],
        )
    )
    doc.build(story)
    return target
