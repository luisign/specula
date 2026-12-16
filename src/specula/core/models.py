from __future__ import annotations
from dataclasses import dataclass, field

@dataclass(frozen=True)
class CpuSnapshot:
    percent_total: float | None = None
    percent_per_core: tuple[float, ...] | None = None
    frequency_mhz: float | None = None
    load_average: tuple[float, float, float] | None = None
    temperature_c: float | None = None

@dataclass(frozen=True)
class MemorySnapshot:
    total: int | None = None
    in_use: int | None = None
    available: int | None = None
    free: int | None = None
    percent: float | None = None
    cached: int | None = None
    buffers: int | None = None
    swap_total: int | None = None
    swap_used: int | None = None
    swap_percent: float | None = None

@dataclass(frozen=True)
class PartitionInfo:
    mountpoint: str
    device: str | None = None
    fstype: str | None = None
    total: int | None = None
    used: int | None = None
    free: int | None = None
    percent: float | None = None


@dataclass(frozen=True)
class StorageSnapshot:
    partitions: tuple[PartitionInfo, ...] | None = None
    total: int | None = None
    used: int | None = None
    free: int | None = None
    percent: float | None = None
    read_bytes_per_s: float | None = None
    write_bytes_per_s: float | None = None


@dataclass(frozen=True)
class SystemInfo:
    distro: str | None = None
    kernel: str | None = None
    architecture: str | None = None
    hostname: str | None = None
    cpu_model: str | None = None
    physical_cores: int | None = None
    logical_cores: int | None = None
    memory_total: int | None = None

@dataclass(frozen=True)
class Snapshot:
    timestamp: float
    cpu: CpuSnapshot
    memory: MemorySnapshot
    uptime_seconds: float | None
    storage: StorageSnapshot = field(default_factory=StorageSnapshot)
