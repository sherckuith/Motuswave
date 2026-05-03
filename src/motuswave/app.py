"""Application entry point."""

from __future__ import annotations

import os
import sys

os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")


def main() -> None:
    """Start MotusWave Desktop."""

    from loguru import logger
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication

    from motuswave.core.config import AppConfig
    from motuswave.main_window import MainWindow

    logger.remove()
    logger.add(sys.stderr, level="INFO")
    logger.add("motuswave.log", rotation="10 MB", retention="7 days", level="INFO")

    app = QApplication(sys.argv)
    app.setApplicationName("MotusWave Desktop")
    app.setApplicationVersion("0.1.0")
    app.setOrganizationName("ARDASYSMIC")
    app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    _apply_stylesheet(app)
    window = MainWindow(config=AppConfig())
    window.resize(1400, 900)
    window.show()
    sys.exit(app.exec())


def _apply_stylesheet(app) -> None:
    app.setStyleSheet(
        """
        QWidget { background: #0d1117; color: #e6edf3; font-size: 13px; }
        QMainWindow, QDialog { background: #0d1117; }
        QMenuBar, QToolBar, QDockWidget::title { background: #161b22; border-bottom: 1px solid #30363d; }
        QMenu { background: #21262d; border: 1px solid #30363d; }
        QMenu::item:selected, QPushButton:hover { background: #2d8cf0; color: white; }
        QTreeWidget, QTextEdit, QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox {
            background: #161b22; border: 1px solid #30363d; border-radius: 4px; padding: 3px;
        }
        QPushButton { background: #21262d; border: 1px solid #30363d; border-radius: 4px; padding: 6px 10px; }
        QTabWidget::pane { border: 1px solid #30363d; }
        QTabBar::tab { background: #161b22; padding: 7px 12px; border: 1px solid #30363d; }
        QTabBar::tab:selected { border-bottom: 2px solid #2d8cf0; }
        QStatusBar { background: #161b22; border-top: 1px solid #30363d; }
        """
    )
