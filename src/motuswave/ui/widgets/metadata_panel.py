"""Editable metadata panel."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QWidget,
)

from motuswave.core.models import ChannelMetadata
from motuswave.core.units import ChannelOrientation, PhysicalQuantity, SensorType


class MetadataPanel(QWidget):
    """Edit metadata for the active channel."""

    metadata_changed = Signal(object)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.metadata: ChannelMetadata | None = None
        self.trace_id = QLineEdit()
        self.trace_id.setReadOnly(True)
        self.quantity = QComboBox()
        self.quantity.addItems([item.value for item in PhysicalQuantity])
        self.orientation = QComboBox()
        self.orientation.addItems([item.value for item in ChannelOrientation])
        self.unit = QLineEdit()
        self.conversion = QDoubleSpinBox()
        self.conversion.setRange(0.0, 1e12)
        self.conversion.setDecimals(6)
        self.sensor = QComboBox()
        self.sensor.addItems([item.value for item in SensorType])
        self.geophone = QDoubleSpinBox()
        self.geophone.setRange(0.0, 1000.0)
        self.geophone.setDecimals(3)
        self.notes = QTextEdit()
        self.apply_button = QPushButton("Apply Metadata")
        self.apply_button.clicked.connect(self._apply)
        layout = QFormLayout(self)
        layout.addRow("Trace", self.trace_id)
        layout.addRow("Quantity", self.quantity)
        layout.addRow("Orientation", self.orientation)
        layout.addRow("Unit", self.unit)
        layout.addRow("Conversion factor", self.conversion)
        layout.addRow("Sensor", self.sensor)
        layout.addRow("Geophone Hz", self.geophone)
        layout.addRow("Notes", self.notes)
        layout.addRow(self.apply_button)

    def set_metadata(self, metadata: ChannelMetadata | None) -> None:
        """Load metadata into the editor."""

        self.metadata = metadata
        enabled = metadata is not None
        self.setEnabled(enabled)
        if not metadata:
            return
        self.trace_id.setText(metadata.trace_id)
        self.quantity.setCurrentText(metadata.physical_quantity.value)
        self.orientation.setCurrentText(metadata.orientation.value)
        self.unit.setText(metadata.unit)
        self.conversion.setValue(float(metadata.conversion_factor))
        self.sensor.setCurrentText(metadata.sensor_type.value)
        self.geophone.setValue(float(metadata.geophone_frequency_hz or 0.0))
        self.notes.setPlainText(metadata.notes)

    def _apply(self) -> None:
        if self.metadata is None:
            return
        updated = self.metadata.model_copy(
            update={
                "physical_quantity": PhysicalQuantity(self.quantity.currentText()),
                "orientation": ChannelOrientation(self.orientation.currentText()),
                "unit": self.unit.text(),
                "conversion_factor": self.conversion.value(),
                "sensor_type": SensorType(self.sensor.currentText()),
                "geophone_frequency_hz": self.geophone.value() or None,
                "notes": self.notes.toPlainText(),
            }
        )
        self.metadata = updated
        self.metadata_changed.emit(updated)
