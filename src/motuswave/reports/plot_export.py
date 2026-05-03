"""Basic Matplotlib plot export helpers."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt


def export_line_plot(x, y, path: str | Path, title: str = "") -> Path:
    """Export a simple scientific line plot to PNG/SVG/PDF based on suffix."""

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(x, y)
    ax.set_title(title)
    ax.set_xlabel("Time (s)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(target)
    plt.close(fig)
    return target
