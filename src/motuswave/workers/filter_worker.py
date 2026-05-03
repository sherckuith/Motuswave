"""Background preprocessing worker."""

from __future__ import annotations

from motuswave.processing.preprocessing import apply_processing_step
from motuswave.workers.base_worker import BaseWorker


class FilterWorker(BaseWorker):
    """Apply a preprocessing step to one channel."""

    def __init__(self, channel, step_name: str, parameters: dict) -> None:
        super().__init__()
        self.channel = channel
        self.step_name = step_name
        self.parameters = parameters

    def execute(self) -> object:
        self.signals.progress.emit(20)
        result = apply_processing_step(self.channel, self.step_name, **self.parameters)
        self.signals.progress.emit(100)
        return result
