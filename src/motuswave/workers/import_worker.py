"""Background MiniSEED import worker."""

from __future__ import annotations

from pathlib import Path

from motuswave.io.import_manager import import_files
from motuswave.workers.base_worker import BaseWorker


class ImportWorker(BaseWorker):
    """Import files without blocking the Qt event loop."""

    def __init__(self, paths: list[str | Path], project) -> None:
        super().__init__()
        self.paths = paths
        self.project = project

    def execute(self) -> object:
        self.signals.progress.emit(5)
        result = import_files(self.paths, self.project)
        self.signals.progress.emit(100)
        return result
