"""Reusable QRunnable worker base."""

from __future__ import annotations

from PySide6.QtCore import QObject, QRunnable, Signal, Slot


class WorkerSignals(QObject):
    """Signals emitted by background workers."""

    started = Signal()
    progress = Signal(int)
    finished = Signal(object)
    error = Signal(str)
    cancelled = Signal()
    status = Signal(str)


class BaseWorker(QRunnable):
    """QRunnable with cancellation and standard signals."""

    def __init__(self) -> None:
        super().__init__()
        self.signals = WorkerSignals()
        self._cancelled = False

    def cancel(self) -> None:
        """Request cancellation."""

        self._cancelled = True

    @property
    def is_cancelled(self) -> bool:
        """Return whether cancellation has been requested."""

        return self._cancelled

    @Slot()
    def run(self) -> None:
        """Execute worker body and emit standardized signals."""

        self.signals.started.emit()
        try:
            if self._cancelled:
                self.signals.cancelled.emit()
                return
            result = self.execute()
            if self._cancelled:
                self.signals.cancelled.emit()
                return
            self.signals.finished.emit(result)
        except Exception as exc:
            self.signals.error.emit(str(exc))

    def execute(self) -> object:
        """Override in subclasses."""

        raise NotImplementedError
