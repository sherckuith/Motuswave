"""Synchronization panel."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QComboBox, QDoubleSpinBox, QFormLayout, QLabel, QPushButton, QWidget


class SynchronizationView(QWidget):
    """Select two channels and estimate/confirm lag."""

    estimate_requested = Signal(str, str, float)
    confirm_requested = Signal(dict)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.source = QComboBox()
        self.receiver = QComboBox()
        self.max_lag = QDoubleSpinBox()
        self.max_lag.setRange(0.01, 60.0)
        self.max_lag.setValue(2.0)
        self.estimate_button = QPushButton("Estimate Cross-Correlation Lag")
        self.estimate_button.clicked.connect(self._estimate)
        self.confirm_button = QPushButton("Confirm Result")
        self.confirm_button.clicked.connect(self._confirm)
        self.result_label = QLabel("Lag: -- ms | Score: --")
        self.current_result: dict | None = None
        layout = QFormLayout(self)
        layout.addRow("Source / reference", self.source)
        layout.addRow("Receiver", self.receiver)
        layout.addRow("Max lag s", self.max_lag)
        layout.addRow(self.estimate_button)
        layout.addRow("Result", self.result_label)
        layout.addRow(self.confirm_button)

    def set_channels(self, trace_ids: list[str]) -> None:
        """Populate channel selectors."""

        current_source = self.source.currentText()
        current_receiver = self.receiver.currentText()
        self.source.clear()
        self.receiver.clear()
        self.source.addItems(trace_ids)
        self.receiver.addItems(trace_ids)
        if current_source in trace_ids:
            self.source.setCurrentText(current_source)
        if current_receiver in trace_ids:
            self.receiver.setCurrentText(current_receiver)
        elif len(trace_ids) > 1:
            self.receiver.setCurrentIndex(1)

    def load_project(self, project) -> None:
        """Display the latest saved synchronization result, if any."""

        if project.synchronization_results:
            self.show_result(project.synchronization_results[-1])

    def show_result(self, result: dict) -> None:
        """Display a synchronization result."""

        self.current_result = result
        self.result_label.setText(
            f"Lag: {result['lag_ms']:.3f} ms | Score: {result['correlation_score']:.4f}"
        )

    def _estimate(self) -> None:
        self.estimate_requested.emit(self.source.currentText(), self.receiver.currentText(), self.max_lag.value())

    def _confirm(self) -> None:
        if self.current_result:
            self.confirm_requested.emit(self.current_result)
