import time
from collections import namedtuple
import psutil
from PySide6.QtWidgets import QLabel
from specula.collectors import storage
from specula.core.models import (
    CpuSnapshot,
    MemorySnapshot,
    PartitionInfo,
    Snapshot,
    StorageSnapshot,
    SystemInfo,
)
from specula.core.monitor import Monitor
from specula.ui.main_window import MainWindow
from specula.utils.formatting import UNAVAILABLE, format_rate

Part = namedtuple("Part", "device mountpoint fstype opts")
Usage = namedtuple("Usage", "total used free percent")
Disk = namedtuple("Disk", "read_bytes write_bytes")

GIB = 1024**3

def _boom(*args, **kwargs):
    raise OSError("sem acesso")

def _fake_system(monkeypatch, usages):
    parts = [
        Part("/dev/sda2", "/", "ext4", "rw"),
        Part("/dev/sda1", "/boot/efi", "vfat", "rw"),
        Part("/dev/sda2", "/var/lib/bind", "ext4", "rw"),
        Part("/dev/loop3", "/snap/core/1", "squashfs", "ro"),
        Part("/dev/sdb1", "/snap/dados", "ext4", "rw"),
    ]
    monkeypatch.setattr(psutil, "disk_partitions", lambda all=False: parts)

    def fake_usage(path):
        value = usages[path]
        if isinstance(value, Exception):
            raise value
        return value

    monkeypatch.setattr(psutil, "disk_usage", fake_usage)

def test_storage_filters_and_aggregates(monkeypatch):
    _fake_system(
        monkeypatch,
        {
            "/": Usage(100 * GIB, 40 * GIB, 60 * GIB, 40.0),
            "/boot/efi": Usage(1 * GIB, 0, 1 * GIB, 0.0),
        },
    )
    snap = storage.collect()

    assert [p.mountpoint for p in snap.partitions] == ["/", "/boot/efi"]
    assert snap.total == 101 * GIB
    assert snap.used == 40 * GIB
    assert snap.free == 61 * GIB
    assert round(snap.percent, 1) == round(40 / 101 * 100, 1)
    assert snap.partitions[0].fstype == "ext4"

def test_storage_unreadable_partition_stays_listed_as_unavailable(monkeypatch):
    _fake_system(
        monkeypatch,
        {
            "/": Usage(100 * GIB, 50 * GIB, 50 * GIB, 50.0),
            "/boot/efi": PermissionError("negado"),
        },
    )
    snap = storage.collect()

    efi = next(p for p in snap.partitions if p.mountpoint == "/boot/efi")
    assert efi.total is None and efi.percent is None
    assert snap.total == 100 * GIB

def test_storage_all_usage_failing_is_unavailable(monkeypatch):
    _fake_system(
        monkeypatch,
        {"/": OSError("x"), "/boot/efi": OSError("x")},
    )
    snap = storage.collect()

    assert len(snap.partitions) == 2
    assert snap.total is None and snap.percent is None

def test_storage_partition_listing_failure_is_unavailable(monkeypatch):
    monkeypatch.setattr(psutil, "disk_partitions", _boom)
    snap = storage.collect()
    assert snap.partitions is None
    assert snap.total is None

def test_storage_real_system_is_coherent():
    snap = storage.collect()
    if snap.total is None:
        return
    assert snap.total > 0
    assert 0.0 <= snap.percent <= 100.0
    assert snap.used + snap.free <= snap.total

def test_io_rates(monkeypatch):
    clock = iter([100.0, 102.0, 104.0, 106.0])
    counters = iter(
        [
            {"sda": Disk(1000, 2000), "sda1": Disk(999, 999), "loop0": Disk(5, 5)},
            {"sda": Disk(3000, 2400), "sda1": Disk(9, 9), "loop0": Disk(50, 50)},
            {"sda": Disk(100, 100)},
        ]
    )
    monkeypatch.setattr(storage.time, "monotonic", lambda: next(clock))
    monkeypatch.setattr(psutil, "disk_io_counters", lambda perdisk=False: next(counters))
    monkeypatch.setattr(storage, "_is_whole_disk", lambda name: name == "sda")
    monkeypatch.setattr(storage, "_last_io", None)

    assert storage._io_rates() is None
    assert storage._io_rates() == (1000.0, 200.0)
    assert storage._io_rates() is None

def test_io_counters_not_supported(monkeypatch):
    monkeypatch.setattr(psutil, "disk_io_counters", lambda perdisk=False: None)
    monkeypatch.setattr(storage, "_last_io", None)
    assert storage._io_rates() is None

def test_format_rate():
    assert format_rate(1536) == "1,5 KiB/s"
    assert format_rate(0) == "0 B/s"
    assert format_rate(None) == UNAVAILABLE
    assert format_rate(-1) == UNAVAILABLE

def _snapshot(storage_snapshot):
    return Snapshot(
        timestamp=time.time(),
        cpu=CpuSnapshot(),
        memory=MemorySnapshot(),
        uptime_seconds=None,
        storage=storage_snapshot,
    )

def _texts(window):
    return [label.text() for label in window.findChildren(QLabel)]

def test_storage_page_shows_partitions_and_rates(qapp):
    monitor = Monitor()
    window = MainWindow(monitor)
    page = window._pages[4]

    monitor.snapshot_ready.emit(
        _snapshot(
            StorageSnapshot(
                partitions=(
                    PartitionInfo("/", "/dev/sda2", "ext4", 100 * GIB, 40 * GIB, 60 * GIB, 40.0),
                    PartitionInfo("/boot/efi", "/dev/sda1", "vfat"),
                ),
                total=100 * GIB,
                used=40 * GIB,
                free=60 * GIB,
                percent=40.0,
                read_bytes_per_s=2 * 1024**2,
                write_bytes_per_s=None,
            )
        )
    )
    qapp.processEvents()

    texts = _texts(window)
    assert "40,0%" in texts
    assert "60,0 GiB" in texts
    assert "2,0 MiB/s" in texts
    assert "/dev/sda2 · ext4" in texts
    assert "/boot/efi" in texts
    assert "Não foi possível ler o uso desta partição" in texts
    assert set(page._partitions._rows) == {"/", "/boot/efi"}

def test_storage_page_updates_and_removes_rows(qapp):
    monitor = Monitor()
    window = MainWindow(monitor)
    page = window._pages[4]

    def partition(mount):
        return PartitionInfo(mount, "/dev/x", "ext4", GIB, GIB // 2, GIB // 2, 50.0)

    monitor.snapshot_ready.emit(_snapshot(StorageSnapshot(partitions=(partition("/"), partition("/mnt")))))
    row = page._partitions._rows["/"]
    monitor.snapshot_ready.emit(_snapshot(StorageSnapshot(partitions=(partition("/"),))))

    assert set(page._partitions._rows) == {"/"}
    assert page._partitions._rows["/"] is row

    monitor.snapshot_ready.emit(_snapshot(StorageSnapshot(partitions=())))
    assert page._partitions._rows == {}

def test_storage_page_with_everything_unavailable(qapp):
    monitor = Monitor()
    window = MainWindow(monitor)

    monitor.snapshot_ready.emit(_snapshot(StorageSnapshot()))
    qapp.processEvents()

    texts = _texts(window)
    assert UNAVAILABLE in texts
    assert "Partições indisponíveis" in texts
