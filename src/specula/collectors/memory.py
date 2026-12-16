from __future__ import annotations
import psutil
from specula.core.models import MemorySnapshot
from specula.utils.safe import or_none

@or_none
def _virtual_memory():
    return psutil.virtual_memory()

@or_none
def _swap_memory():
    return psutil.swap_memory()

def collect() -> MemorySnapshot:
    vm = _virtual_memory()
    sw = _swap_memory()

    values: dict[str, object] = {}
    if vm is not None:
        values.update(
            total=vm.total,
            in_use=vm.total - vm.available,
            available=vm.available,
            free=vm.free,
            percent=float(vm.percent),
            cached=getattr(vm, "cached", None),
            buffers=getattr(vm, "buffers", None),
        )
    if sw is not None:
        values.update(
            swap_total=sw.total,
            swap_used=sw.used,
            swap_percent=float(sw.percent) if sw.total else None,
        )
    return MemorySnapshot(**values)
