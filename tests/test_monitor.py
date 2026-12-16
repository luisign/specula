from PySide6.QtCore import QEventLoop, QTimer

from specula.core.models import Snapshot, SystemInfo
from specula.core.monitor import Monitor

def test_monitor_delivers_snapshots_without_blocking(qapp):
    monitor = Monitor(interval_ms=100)
    snapshots: list[Snapshot] = []
    infos: list[SystemInfo] = []
    loop = QEventLoop()

    def on_snapshot(snapshot):
        snapshots.append(snapshot)
        if len(snapshots) >= 3:
            loop.quit()

    monitor.snapshot_ready.connect(on_snapshot)
    monitor.system_info_ready.connect(infos.append)

    QTimer.singleShot(5000, loop.quit)
    monitor.start()
    loop.exec()
    monitor.stop()

    assert len(snapshots) >= 3
    assert len(infos) == 1
    assert snapshots[-1].memory.total
