from __future__ import annotations
import time
from PySide6.QtCore import QObject, QThread, QTimer, Signal, Slot
from specula.collectors import cpu, memory, storage, system
from specula.core.models import (
    CpuSnapshot,
    MemorySnapshot,
    Snapshot,
    StorageSnapshot,
    SystemInfo,
)
from specula.utils.safe import call_or

class _Worker(QObject):

    snapshot_ready = Signal(object)
    system_info_ready = Signal(object)

    @Slot()
    def prepare(self) -> None:
        cpu.prime()
        storage.prime()
        self.system_info_ready.emit(call_or(system.collect_info, SystemInfo()))

    @Slot()
    def collect(self) -> None:
        self.snapshot_ready.emit(
            Snapshot(
                timestamp=time.time(),
                cpu=call_or(cpu.collect, CpuSnapshot()),
                memory=call_or(memory.collect, MemorySnapshot()),
                uptime_seconds=call_or(system.uptime_seconds, None),
                storage=call_or(storage.collect, StorageSnapshot()),
            )
        )

class Monitor(QObject):
    snapshot_ready = Signal(object)
    system_info_ready = Signal(object)
    collect_requested = Signal()

    def __init__(self, interval_ms: int = 1000, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._busy = False

        self._thread = QThread(self)
        self._worker = _Worker()
        self._worker.moveToThread(self._thread)

        self._thread.started.connect(self._worker.prepare)
        self._thread.finished.connect(self._worker.deleteLater)
        self.collect_requested.connect(self._worker.collect)
        self._worker.snapshot_ready.connect(self._on_snapshot)
        self._worker.system_info_ready.connect(self.system_info_ready)

        self._timer = QTimer(self)
        self._timer.setInterval(interval_ms)
        self._timer.timeout.connect(self._on_tick)

    def start(self) -> None:
        self._thread.start()
        self._timer.start()

    def stop(self) -> None:
        self._timer.stop()
        self._thread.quit()
        self._thread.wait(3000)

    @Slot()
    def _on_tick(self) -> None:
        if self._busy:
            return
        self._busy = True
        self.collect_requested.emit()

    @Slot(object)
    def _on_snapshot(self, snapshot: Snapshot) -> None:
        self._busy = False
        self.snapshot_ready.emit(snapshot)
