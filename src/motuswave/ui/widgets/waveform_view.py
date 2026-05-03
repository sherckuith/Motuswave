"""PyQtGraph stacked waveform viewer."""

from __future__ import annotations

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QVBoxLayout, QWidget

from motuswave.core.constants import CHANNEL_COLORS, WAVEFORM_MAX_POINTS
from motuswave.core.models import ChannelData


class WaveformView(QWidget):
    """Display stacked seismic traces with independent axes and actual units."""

    window_selected = Signal(float, float)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.time_axis_mode = "relative"
        self.channels: list[ChannelData] = []

        self.layout_widget = pg.GraphicsLayoutWidget()
        self.layout_widget.setBackground("w")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.layout_widget)

        self.plots: list[pg.PlotItem] = []
        self.regions: list[pg.LinearRegionItem] = []

    def set_channels(self, channels: list[ChannelData]) -> None:
        """Set visible channels and redraw."""
        self.channels = channels
        self.redraw()

    def set_time_axis_mode(self, mode: str) -> None:
        """Switch between relative and UTC labels; plotting remains numeric for performance."""
        self.time_axis_mode = mode
        if self.plots:
            self.plots[-1].setLabel("bottom", "UTC seconds from record start" if mode == "utc" else "Time", units="s")

    def autoscale_all(self) -> None:
        """Autoscale all subplots."""
        for plot in self.plots:
            plot.autoRange()

    def redraw(self) -> None:
        """Redraw all traces in independent vertically stacked plots."""
        self.layout_widget.clear()
        self.plots.clear()
        self.regions.clear()

        if not self.channels:
            return

        max_time = 1.0
        first_plot = None

        for index, channel in enumerate(self.channels):
            plot = self.layout_widget.addPlot(row=index, col=0)
            self.plots.append(plot)

            plot.showGrid(x=True, y=True, alpha=0.25)
            if index < len(self.channels) - 1:
                plot.hideAxis('bottom')
            else:
                plot.setLabel("bottom", "UTC seconds" if self.time_axis_mode == "utc" else "Time", units="s", **{'color': '#000000'})

            if first_plot is not None:
                plot.setXLink(first_plot)
            else:
                first_plot = plot

            factor = channel.metadata.conversion_factor or 1.0
            y_unit = channel.metadata.unit
            y_scale = 1.0

            if channel.metadata.physical_quantity.value == "velocity":
                if y_unit == "m/s":
                    y_unit = "mm/s"
                    y_scale = 1000.0
            elif channel.metadata.physical_quantity.value == "acceleration":
                if y_unit in {"m/s^2", "m/s²"}:
                    y_unit = "g"
                    y_scale = 1.0 / 9.80665

            y_multiplier = y_scale / factor

            x = channel.times
            y = channel.data * y_multiplier
            x_plot, y_plot = _downsample(x, y)

            color = CHANNEL_COLORS.get(channel.metadata.channel, CHANNEL_COLORS["DEFAULT"])
            plot.plot(x_plot, y_plot, pen=pg.mkPen(color, width=1.2), name=channel.metadata.trace_id)

            if channel.processed_data is not None:
                yp = channel.processed_data * y_multiplier
                xp_plot, yp_plot = _downsample(x, yp)
                plot.plot(xp_plot, yp_plot, pen=pg.mkPen("#000000", width=1.0, style=Qt.PenStyle.DashLine))

            # Configure axes for white background
            axis_pen = pg.mkPen(color='#888888')
            text_pen = pg.mkPen(color='#000000')

            left_axis = plot.getAxis('left')
            left_axis.setPen(axis_pen)
            left_axis.setTextPen(text_pen)

            bottom_axis = plot.getAxis('bottom')
            bottom_axis.setPen(axis_pen)
            bottom_axis.setTextPen(text_pen)

            # Set Title and Y label
            plot.setLabel("left", channel.metadata.trace_id, units=y_unit, **{'color': '#000000'})

            info_text = f"fs={channel.metadata.sampling_rate:g} Hz | n={channel.data.size}"
            plot.setTitle(f"<span style='color: #000000; font-size: 10pt; font-weight: bold;'>{channel.metadata.trace_id}</span> <span style='color: #555555; font-size: 9pt;'>| {info_text}</span>")

            if x.size:
                max_time = max(max_time, float(x[-1]))

        # Add synchronized regions
        region_max = min(max_time, max_time * 0.1 if max_time > 10 else max_time)
        for plot in self.plots:
            region = pg.LinearRegionItem([0, region_max])
            region.setZValue(10)

            def make_updater(current):
                def update_others():
                    start, end = current.getRegion()
                    for r in self.regions:
                        if r is not current:
                            r.blockSignals(True)
                            r.setRegion([start, end])
                            r.blockSignals(False)
                    self._emit_window()
                return update_others

            region.sigRegionChangeFinished.connect(make_updater(region))
            self.regions.append(region)
            plot.addItem(region)

    def _emit_window(self) -> None:
        if self.regions:
            start, end = self.regions[0].getRegion()
            self.window_selected.emit(float(start), float(end))


def _downsample(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if x.size <= WAVEFORM_MAX_POINTS:
        return x, y
    step = int(np.ceil(x.size / WAVEFORM_MAX_POINTS))
    return x[::step], y[::step]
