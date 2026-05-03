"""Station and channel tree widget."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QTreeWidget, QTreeWidgetItem

from motuswave.core.models import MotusProject


class StationTree(QTreeWidget):
    """Tree of imported stations and channels."""

    channel_selected = Signal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setHeaderLabels(["Station / Channel", "Type"])
        self.itemSelectionChanged.connect(self._on_selection_changed)

    def set_project(self, project: MotusProject) -> None:
        """Populate tree from project metadata."""

        self.clear()
        for station in project.stations:
            station_item = QTreeWidgetItem([station.name or station.id, station.instrument_type.value])
            station_item.setData(0, 256, station.id)
            self.addTopLevelItem(station_item)
            for channel in station.channels:
                item = QTreeWidgetItem([channel.trace_id, channel.physical_quantity.value])
                item.setData(0, 256, channel.trace_id)
                station_item.addChild(item)
            station_item.setExpanded(True)

    def _on_selection_changed(self) -> None:
        items = self.selectedItems()
        if items:
            value = items[0].data(0, 256)
            if value and "." in value:
                self.channel_selected.emit(value)
