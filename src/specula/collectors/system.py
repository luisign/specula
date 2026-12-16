from __future__ import annotations
import platform
import socket
import psutil
from specula.core.models import SystemInfo
from specula.utils.safe import or_none

@or_none
def _cpu_model() -> str | None:
    with open("/proc/cpuinfo", encoding="utf-8") as handle:
        for line in handle:
            if line.lower().startswith("model name"):
                return line.partition(":")[2].strip() or None
    return platform.processor() or None

@or_none
def _distro() -> str | None:
    info = platform.freedesktop_os_release()
    return info.get("PRETTY_NAME") or info.get("NAME")

@or_none
def _kernel() -> str | None:
    return platform.release() or None

@or_none
def _architecture() -> str | None:
    return platform.machine() or None

@or_none
def _hostname() -> str | None:
    return socket.gethostname() or None

@or_none
def _physical_cores() -> int | None:
    return psutil.cpu_count(logical=False)

@or_none
def _logical_cores() -> int | None:
    return psutil.cpu_count(logical=True)

@or_none
def _memory_total() -> int | None:
    return psutil.virtual_memory().total

def collect_info() -> SystemInfo:
    return SystemInfo(
        distro=_distro(),
        kernel=_kernel(),
        architecture=_architecture(),
        hostname=_hostname(),
        cpu_model=_cpu_model(),
        physical_cores=_physical_cores(),
        logical_cores=_logical_cores(),
        memory_total=_memory_total(),
    )

@or_none
def uptime_seconds() -> float | None:
    with open("/proc/uptime", encoding="utf-8") as handle:
        return float(handle.read().split()[0])
