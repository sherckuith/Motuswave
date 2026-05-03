"""Preprocessing controls."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QPushButton,
    QSpinBox,
    QWidget,
)


class FilterPanel(QWidget):
    """Configure a preprocessing step for the active channel."""

    apply_requested = Signal(str, dict)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.step = QComboBox()
        self.step.addItems(["remove_mean", "detrend", "baseline_correction", "taper", "highpass", "lowpass", "bandpass", "notch", "integrate", "differentiate"])
        self.lowcut = QDoubleSpinBox()
        self.lowcut.setRange(0.001, 1000.0)
        self.lowcut.setValue(0.5)
        self.highcut = QDoubleSpinBox()
        self.highcut.setRange(0.001, 1000.0)
        self.highcut.setValue(20.0)
        self.notch = QDoubleSpinBox()
        self.notch.setRange(0.001, 1000.0)
        self.notch.setValue(50.0)
        self.order = QSpinBox()
        self.order.setRange(1, 12)
        self.order.setValue(4)
        self.zero_phase = QCheckBox("Zero phase")
        self.zero_phase.setChecked(True)
        self.apply_button = QPushButton("Apply")
        self.apply_button.clicked.connect(self._emit)
        layout = QFormLayout(self)
        layout.addRow("Step", self.step)
        layout.addRow("Lowcut Hz", self.lowcut)
        layout.addRow("Highcut Hz", self.highcut)
        layout.addRow("Notch Hz", self.notch)
        layout.addRow("Order", self.order)
        layout.addRow(self.zero_phase)
        layout.addRow(self.apply_button)

    def _emit(self) -> None:
        step = self.step.currentText()
        params = {
            "lowcut": self.lowcut.value(),
            "highcut": self.highcut.value(),
            "frequency": self.notch.value(),
            "order": self.order.value(),
            "zero_phase": self.zero_phase.isChecked(),
            "kind": "linear",
        }
        self.apply_requested.emit(step, params)
