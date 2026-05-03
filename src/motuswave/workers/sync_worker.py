"""Background synchronization worker."""

from __future__ import annotations

from motuswave.processing.synchronization import estimate_lag_cross_correlation
from motuswave.workers.base_worker import BaseWorker


class SyncWorker(BaseWorker):
    """Estimate lag between two channels without blocking UI."""

    def __init__(self, channel_a, channel_b, max_lag_seconds: float = 2.0) -> None:
        super().__init__()
        self.channel_a = channel_a
        self.channel_b = channel_b
        self.max_lag_seconds = max_lag_seconds

    def execute(self) -> object:
        self.signals.progress.emit(25)
        fs = float(self.channel_a.metadata.sampling_rate or self.channel_b.metadata.sampling_rate)
        lag, score = estimate_lag_cross_correlation(
            self.channel_a.active_data(),
            self.channel_b.active_data(),
            fs,
            self.max_lag_seconds,
        )
        self.signals.progress.emit(100)
        return {
            "source_channel": self.channel_a.metadata.trace_id,
            "receiver_channel": self.channel_b.metadata.trace_id,
            "lag_seconds": lag,
            "lag_ms": lag * 1000.0,
            "correlation_score": score,
        }
