from __future__ import annotations
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QStackedWidget, QWidget
from specula.core.models import Snapshot, SystemInfo
from specula.core.monitor import Monitor
from specula.ui.sections import SECTIONS
from specula.ui.sidebar import Sidebar

class MainWindow(QMainWindow):
    def __init__(self, monitor: Monitor) -> None:
        super().__init__()
        self.setWindowTitle("Specula")
        self.resize(1040, 700)
        self.setMinimumSize(800, 540)

        self._pages = [section.factory() for section in SECTIONS]
        self._stack = QStackedWidget()
        for page in self._pages:
            self._stack.addWidget(page)

        self._sidebar = Sidebar(SECTIONS)
        self._sidebar.section_changed.connect(self._stack.setCurrentIndex)

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._sidebar)
        layout.addWidget(self._stack, 1)
        self.setCentralWidget(central)

        for index, section in enumerate(SECTIONS):
            if section.enabled:
                shortcut = QShortcut(QKeySequence(f"Ctrl+{index + 1}"), self)
                shortcut.activated.connect(lambda i=index: self._sidebar.select(i))

        monitor.snapshot_ready.connect(self._on_snapshot)
        monitor.system_info_ready.connect(self._on_system_info)

        self._sidebar.select(0)

    def _on_snapshot(self, snapshot: Snapshot) -> None:
        for page in self._pages:
            page.on_snapshot(snapshot)

    def _on_system_info(self, info: SystemInfo) -> None:
        for page in self._pages:
            page.on_system_info(info)
