"""
MotusWave Desktop — Ventana principal.

Layout de docks PySide6:
  ┌─────────────────────────────────────────────────────────────┐
  │ MenuBar + ToolBar                                           │
  ├──────────────┬──────────────────────────────────────────────┤
  │ DockLeft     │  Central (WaveformView)                      │
  │ StationTree  │                                              │
  ├──────────────┼──────────────────────────────────────────────┤
  │              │  DockBottom (Tabs: Metadata | Preproceso |   │
  │              │              Sincronización | Log)           │
  └──────────────┴──────────────────────────────────────────────┘
  StatusBar
"""

from __future__ import annotations

from pathlib import Path

from loguru import logger
from PySide6.QtCore import Qt, QThreadPool
from PySide6.QtWidgets import (
    QDockWidget,
    QFileDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QTabWidget,
    QTextEdit,
    QWidget,
)

from motuswave.core.config import AppConfig
from motuswave.core.models import ChannelData, ChannelMetadata, MotusProject, Station
from motuswave.core.project import load_project, save_project
from motuswave.ui.widgets.filter_panel import FilterPanel
from motuswave.ui.widgets.metadata_panel import MetadataPanel
from motuswave.ui.widgets.station_tree import StationTree
from motuswave.ui.widgets.synchronization_view import SynchronizationView
from motuswave.ui.widgets.waveform_view import WaveformView
from motuswave.workers.sync_worker import SyncWorker


class MainWindow(QMainWindow):
    """Ventana principal de MotusWave Desktop."""

    def __init__(
        self,
        config: AppConfig | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._config = config or AppConfig()
        self._project = MotusProject()
        self._current_path: Path | None = None
        self._thread_pool = QThreadPool.globalInstance()
        self._thread_pool.setMaxThreadCount(4)
        self._current_channel_id: str | None = None
        self._current_station_id: str | None = None
        self._loaded_channels: list[ChannelData] = []
        self._is_dirty: bool = False

        self._setup_window()
        self._setup_central()   # Must be before _setup_menu (toolbar refs it)
        self._setup_menu()
        self._setup_toolbar()
        self._setup_docks()
        self._setup_statusbar()
        self._connect_signals()

        self._status("MotusWave Desktop listo. Cree o abra un proyecto para comenzar.")

    # ─── Setup ────────────────────────────────────────────────────────────────

    def _setup_window(self) -> None:
        self.setWindowTitle("MotusWave Desktop — Sin título")
        self.resize(1400, 900)
        self.setMinimumSize(1024, 700)
        self.setDockOptions(
            QMainWindow.DockOption.AllowNestedDocks |
            QMainWindow.DockOption.AllowTabbedDocks
        )

    def _setup_central(self) -> None:
        self._waveform_view = WaveformView()
        self.setCentralWidget(self._waveform_view)

    def _setup_menu(self) -> None:
        mb = self.menuBar()

        file_menu = mb.addMenu("Archivo")
        act_new = file_menu.addAction("Nuevo proyecto")
        act_new.setShortcut("Ctrl+N")
        act_new.triggered.connect(self._on_new_project)

        act_open = file_menu.addAction("Abrir proyecto…")
        act_open.setShortcut("Ctrl+O")
        act_open.triggered.connect(self._on_open_project)

        act_save = file_menu.addAction("Guardar proyecto")
        act_save.setShortcut("Ctrl+S")
        act_save.triggered.connect(self._on_save_project)

        act_save_as = file_menu.addAction("Guardar proyecto como…")
        act_save_as.setShortcut("Ctrl+Shift+S")
        act_save_as.triggered.connect(self._on_save_project_as)

        file_menu.addSeparator()
        act_import = file_menu.addAction("Importar archivos MiniSEED…")
        act_import.setShortcut("Ctrl+I")
        act_import.triggered.connect(self._on_import_files)

        file_menu.addSeparator()
        act_quit = file_menu.addAction("Salir")
        act_quit.setShortcut("Ctrl+Q")
        act_quit.triggered.connect(self.close)

        self._view_menu = mb.addMenu("Vista")
        act_autoscale = self._view_menu.addAction("Auto-escala señales")
        act_autoscale.setShortcut("Ctrl+R")
        act_autoscale.triggered.connect(self._waveform_view.autoscale_all)

        help_menu = mb.addMenu("Ayuda")
        help_menu.addAction("Acerca de MotusWave").triggered.connect(self._show_about)

    def _setup_toolbar(self) -> None:
        tb = self.addToolBar("Principal")
        tb.setMovable(False)
        tb.addAction("📂 Importar", self._on_import_files)
        tb.addAction("💾 Guardar", self._on_save_project)
        tb.addSeparator()
        tb.addAction("🔄 Auto-escala", self._waveform_view.autoscale_all)

    def _setup_docks(self) -> None:
        self._station_tree = StationTree()
        self._dock_left = QDockWidget("Estaciones y Canales", self)
        self._dock_left.setObjectName("dock_stations")
        self._dock_left.setWidget(self._station_tree)
        self._dock_left.setMinimumWidth(260)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self._dock_left)

        tabs = QTabWidget()
        tabs.setTabPosition(QTabWidget.TabPosition.North)

        self._metadata_panel = MetadataPanel()
        tabs.addTab(self._metadata_panel, "📋 Metadatos")

        self._preprocessing_panel = FilterPanel()
        tabs.addTab(self._preprocessing_panel, "🔧 Filtros")

        self._sync_panel = SynchronizationView()
        tabs.addTab(self._sync_panel, "🔗 Sincronización")

        self._log_view = QTextEdit()
        self._log_view.setReadOnly(True)
        self._log_view.setStyleSheet(
            "font-family: monospace; font-size: 11px; "
            "background: #0d1117; color: #8b949e;"
        )
        tabs.addTab(self._log_view, "📜 Log")

        self._dock_bottom = QDockWidget("Panel de Análisis", self)
        self._dock_bottom.setObjectName("dock_analysis")
        self._dock_bottom.setWidget(tabs)
        self._dock_bottom.setMinimumHeight(260)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self._dock_bottom)

        self._view_menu.addSeparator()
        self._view_menu.addAction(self._dock_left.toggleViewAction())
        self._view_menu.addAction(self._dock_bottom.toggleViewAction())

    def _setup_statusbar(self) -> None:
        sb = self.statusBar()
        self._status_label = QLabel("Listo")
        self._status_label.setStyleSheet("color: #8b949e; padding: 0 8px;")
        sb.addWidget(self._status_label, 1)

        self._progress_bar = QProgressBar()
        self._progress_bar.setVisible(False)
        self._progress_bar.setMaximumWidth(200)
        self._progress_bar.setMaximumHeight(16)
        sb.addPermanentWidget(self._progress_bar)

    def _connect_signals(self) -> None:
        self._station_tree.channel_selected.connect(self._on_channel_selected)
        self._waveform_view.window_selected.connect(self._on_selection_changed)
        self._metadata_panel.metadata_changed.connect(self._on_metadata_changed)
        self._preprocessing_panel.apply_requested.connect(self._on_apply_filter)
        self._sync_panel.estimate_requested.connect(self._on_estimate_sync)
        self._sync_panel.confirm_requested.connect(self._on_sync_result)
        logger.add(self._log_sink, level="DEBUG",
                   format="{time:HH:mm:ss} | {level} | {message}")

    # ─── Operaciones de archivo ───────────────────────────────────────────────

    def _on_new_project(self) -> None:
        if self._is_dirty and not self._confirm_discard():
            return
        self._current_path = None
        self._loaded_channels.clear()
        self._station_tree.clear()
        self._metadata_panel.set_metadata(None)
        self._is_dirty = False
        self._update_title()
        self._status("Nuevo proyecto creado.")

    def _on_open_project(self) -> None:
        if self._is_dirty and not self._confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Abrir proyecto MotusWave",
            str(self._config.default_project_dir),
            "Proyectos MotusWave (*.motus);;Todos los archivos (*)"
        )
        if not path:
            return
        try:
            self._project = load_project(Path(path))
            self._current_path = Path(path)

            # Load the data for existing imported files
            if self._project.imported_files:
                from motuswave.io.import_manager import import_files
                _, loaded_channels = import_files(self._project.imported_files, self._project)
                self._loaded_channels = loaded_channels
            else:
                self._loaded_channels = []

            self._config.recent_projects.append(path)
            self._config.default_project_dir = Path(path).parent
            self._station_tree.set_project(self._project)
            self._waveform_view.set_channels(self._loaded_channels)
            self._sync_panel.load_project(self._project)
            self._is_dirty = False
            self._update_title()
            self._status(f"Proyecto abierto: {self._project.metadata.project_name}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo abrir el proyecto:\n{e}")

    def _on_save_project(self) -> None:
        if self._current_path is None:
            self._on_save_project_as()
            return
        try:
            save_project(self._project, self._current_path)
            self._is_dirty = False
            self._update_title()
            self._status("Proyecto guardado.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar:\n{e}")

    def _on_save_project_as(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Guardar proyecto como…",
            str(self._config.default_project_dir),
            "Proyectos MotusWave (*.motus)"
        )
        if not path:
            return
        if not path.endswith(".motus"):
            path += ".motus"
        try:
            self._current_path = save_project(self._project, Path(path))
            self._config.recent_projects.append(path)
            self._config.default_project_dir = Path(path).parent
            self._is_dirty = False
            self._update_title()
            self._status(f"Proyecto guardado como: {path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar:\n{e}")

    def _on_import_files(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Importar archivos sísmicos",
            str(self._config.default_project_dir),
            "Archivos MiniSEED (*.mseed *.seed);;Todos los archivos (*)"
        )
        if not paths:
            return
        self._config.default_project_dir = Path(paths[0]).parent
        self._start_import(paths)

    def _start_import(self, paths: list[str]) -> None:
        from motuswave.workers.import_worker import ImportWorker
        worker = ImportWorker(paths=paths, project=self._project)
        worker.signals.started.connect(lambda: self._show_progress(True))
        worker.signals.progress.connect(self._progress_bar.setValue)
        worker.signals.status.connect(self._status)
        worker.signals.finished.connect(self._on_import_finished)
        worker.signals.error.connect(
            lambda msg: QMessageBox.critical(self, "Error de importación", msg)
        )
        self._thread_pool.start(worker)

    def _on_import_finished(self, result: tuple) -> None:
        motus_project, imported_channels = result
        self._project = motus_project
        self._show_progress(False)
        self._station_tree.set_project(self._project)

        for new_ch in imported_channels:
            self._loaded_channels = [c for c in self._loaded_channels if c.metadata.trace_id != new_ch.metadata.trace_id]
            self._loaded_channels.append(new_ch)

        self._waveform_view.set_channels(self._loaded_channels)

        trace_ids = [ch.metadata.trace_id for ch in self._loaded_channels]
        self._sync_panel.set_channels(trace_ids)
        self._is_dirty = True
        self._update_title()
        self._status(f"Importación completa: {len(imported_channels)} canales importados.")

    def _load_station_waveforms(self, station: Station) -> None:
        pass # Already handled by set_channels

    # ─── Slots de UI ──────────────────────────────────────────────────────────

    def _on_channel_selected(self, channel_id: str) -> None:
        self._current_channel_id = channel_id
        ch_meta = self._find_channel_metadata(channel_id)
        if ch_meta:
            self._metadata_panel.set_metadata(ch_meta)

    def _on_station_selected(self, station_id: str) -> None:
        self._current_station_id = station_id

    def _on_selection_changed(self, t_start: float, t_end: float) -> None:
        pass

    def _on_metadata_changed(self, metadata: ChannelMetadata) -> None:
        for i, channel in enumerate(self._loaded_channels):
            if channel.metadata.trace_id == metadata.trace_id:
                self._loaded_channels[i] = channel.model_copy(update={"metadata": metadata}, deep=True)
                break
        self._project.upsert_station_channel(metadata)
        self._station_tree.set_project(self._project)
        self._waveform_view.set_channels(self._loaded_channels)
        self._is_dirty = True
        self._update_title()

    def _on_pipeline_changed(self, channel_id: str) -> None:
        self._is_dirty = True
        self._update_title()

    def _on_apply_filter(self, step_name: str, params: dict) -> None:
        if not self._current_channel_id:
            return

        selected_ch = next((c for c in self._loaded_channels if c.metadata.trace_id == self._current_channel_id), None)
        if selected_ch is None:
            return

        target_quantity = selected_ch.metadata.physical_quantity

        try:
            from motuswave.processing.preprocessing import apply_processing_step
            updated_count = 0
            for i, c in enumerate(self._loaded_channels):
                if c.metadata.physical_quantity == target_quantity:
                    new_ch = apply_processing_step(c, step_name, **params)
                    self._loaded_channels[i] = new_ch
                    updated_count += 1

            self._waveform_view.set_channels(self._loaded_channels)
            self._is_dirty = True
            self._update_title()
            self._status(f"Filtro aplicado a {updated_count} canales de tipo {target_quantity.value}.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo aplicar el pipeline:\n{e}")

    def _on_estimate_sync(self, source_id: str, receiver_id: str, max_lag: float) -> None:
        source = next((c for c in self._loaded_channels if c.metadata.trace_id == source_id), None)
        receiver = next((c for c in self._loaded_channels if c.metadata.trace_id == receiver_id), None)
        if source is None or receiver is None or source_id == receiver_id:
            QMessageBox.information(self, "Sincronización", "Seleccione dos canales distintos.")
            return
        worker = SyncWorker(source, receiver, max_lag)
        worker.signals.started.connect(lambda: self._show_progress(True))
        worker.signals.progress.connect(self._progress_bar.setValue)
        worker.signals.finished.connect(self._on_sync_estimated)
        worker.signals.error.connect(lambda msg: QMessageBox.critical(self, "Error de sincronización", msg))
        self._thread_pool.start(worker)

    def _on_sync_estimated(self, result: dict) -> None:
        self._show_progress(False)
        self._sync_panel.show_result(result)
        self._status(f"Lag estimado: {result['lag_ms']:.3f} ms | score={result['correlation_score']:.4f}")

    def _on_sync_result(self, result: object) -> None:
        if isinstance(result, dict):
            self._project.synchronization_results.append(result)
        self._is_dirty = True
        self._update_title()
        self._status("Sincronización registrada en el proyecto.")

    # ─── Helpers ──────────────────────────────────────────────────────────────

    def _find_channel_metadata(self, channel_id: str) -> ChannelMetadata | None:
        for station in self._project.stations:
            for ch in station.channels:
                if ch.trace_id == channel_id:
                    return ch
        return None

    def _find_station_for_channel(self, channel_id: str) -> Station | None:
        for station in self._project.stations:
            for ch in station.channels:
                if ch.trace_id == channel_id:
                    return station
        return None

    def _show_progress(self, visible: bool) -> None:
        self._progress_bar.setVisible(visible)
        if visible:
            self._progress_bar.setValue(0)

    def _status(self, message: str) -> None:
        self._status_label.setText(message)

    def _update_title(self) -> None:
        name = self._project.metadata.project_name
        dirty = " *" if self._is_dirty else ""
        self.setWindowTitle(f"MotusWave Desktop — {name}{dirty}")

    def _confirm_discard(self) -> bool:
        reply = QMessageBox.question(
            self, "Cambios sin guardar",
            "Hay cambios sin guardar. ¿Desea descartarlos?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return reply == QMessageBox.StandardButton.Yes

    def _show_about(self) -> None:
        QMessageBox.about(
            self, "Acerca de MotusWave Desktop",
            "<h2>MotusWave Desktop v0.1.0</h2>"
            "<p>Aplicación profesional para procesamiento sísmico.</p>"
            "<p><b>HVSR/Nakamura · RAASW · Vs30</b></p><hr/>"
            "<p>© 2024–2026 Ing. Angel Yaguana, Dr. hc.<br/>"
            "ARDASYSMIC — ardasysmic.com</p>"
        )

    def _log_sink(self, message) -> None:
        try:
            self._log_view.append(str(message).strip())
        except Exception:
            pass

    def closeEvent(self, event) -> None:
        if self._is_dirty:
            reply = QMessageBox.question(
                self, "Salir",
                "Hay cambios sin guardar. ¿Guardar antes de salir?",
                QMessageBox.StandardButton.Save |
                QMessageBox.StandardButton.Discard |
                QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Save,
            )
            if reply == QMessageBox.StandardButton.Save:
                self._on_save_project()
            elif reply == QMessageBox.StandardButton.Cancel:
                event.ignore()
                return
        event.accept()
