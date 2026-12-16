from __future__ import annotations

import logging
import signal
import sys

from PySide6.QtWidgets import QApplication

from specula.core.monitor import Monitor
from specula.ui.main_window import MainWindow
from specula.ui.theme import STYLESHEET


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    app = QApplication(sys.argv)
    app.setApplicationName("Specula")
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)

    monitor = Monitor(interval_ms=1000)
    window = MainWindow(monitor)
    app.aboutToQuit.connect(monitor.stop)

    monitor.start()
    window.show()

    signal.signal(signal.SIGINT, signal.SIG_DFL)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
