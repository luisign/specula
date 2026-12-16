from __future__ import annotations
import os
import time
import psutil
from specula.core.models import PartitionInfo, StorageSnapshot
from specula.utils.safe import or_none

_IGNORED_FSTYPES = {"squashfs"}
_IGNORED_DEVICE_PREFIXES = ("/dev/loop",)
_IGNORED_MOUNT_PREFIXES = ("/snap/", "/var/snap/", "/var/lib/snapd/")

_IGNORED_DISK_PREFIXES = ("loop", "ram", "zram", "dm-", "md", "sr", "fd", "nbd")

_last_io: tuple[float, int, int] | None = None

def prime() -> None:
    _io_rates()

def _is_relevant(part) -> bool:
    if part.fstype in _IGNORED_FSTYPES:
        return False
    if part.device.startswith(_IGNORED_DEVICE_PREFIXES):
        return False
    return not part.mountpoint.startswith(_IGNORED_MOUNT_PREFIXES)

@or_none
def _list_partitions() -> list | None:
    seen: dict[str, object] = {}
    for part in psutil.disk_partitions(all=False):
        if not _is_relevant(part):
            continue
        known = seen.get(part.device)
        if known is None or len(part.mountpoint) < len(known.mountpoint):
            seen[part.device] = part
    return sorted(seen.values(), key=lambda p: (p.mountpoint != "/", p.mountpoint))

@or_none
def _usage(mountpoint: str):
    return psutil.disk_usage(mountpoint)

def _partition_info(part) -> PartitionInfo:
    usage = _usage(part.mountpoint)
    if usage is None:
        return PartitionInfo(
            mountpoint=part.mountpoint,
            device=part.device or None,
            fstype=part.fstype or None,
        )
    return PartitionInfo(
        mountpoint=part.mountpoint,
        device=part.device or None,
        fstype=part.fstype or None,
        total=usage.total,
        used=usage.used,
        free=usage.free,
        percent=float(usage.percent),
    )

def _is_whole_disk(name: str) -> bool:
    return os.path.exists(f"/sys/block/{name}") and not name.startswith(
        _IGNORED_DISK_PREFIXES
    )

@or_none
def _io_rates() -> tuple[float, float] | None:
    global _last_io

    counters = psutil.disk_io_counters(perdisk=True)
    if not counters:
        return None

    disks = [c for name, c in counters.items() if _is_whole_disk(name)]
    if not disks:
        return None

    now = time.monotonic()
    read_total = sum(c.read_bytes for c in disks)
    write_total = sum(c.write_bytes for c in disks)
    previous, _last_io = _last_io, (now, read_total, write_total)

    if previous is None:
        return None
    elapsed = now - previous[0]
    if elapsed <= 0:
        return None
    read = (read_total - previous[1]) / elapsed
    write = (write_total - previous[2]) / elapsed
    if read < 0 or write < 0:
        return None
    return read, write

def collect() -> StorageSnapshot:
    rates = _io_rates()
    read, write = rates if rates else (None, None)

    parts = _list_partitions()
    if parts is None:
        return StorageSnapshot(read_bytes_per_s=read, write_bytes_per_s=write)

    partitions = tuple(_partition_info(p) for p in parts)
    measured = [p for p in partitions if p.total is not None]

    if not measured:
        return StorageSnapshot(
            partitions=partitions, read_bytes_per_s=read, write_bytes_per_s=write
        )

    total = sum(p.total for p in measured)
    used = sum(p.used for p in measured)
    free = sum(p.free for p in measured)
    percent = used / (used + free) * 100 if used + free > 0 else None
    return StorageSnapshot(
        partitions=partitions,
        total=total,
        used=used,
        free=free,
        percent=percent,
        read_bytes_per_s=read,
        write_bytes_per_s=write,
    )
