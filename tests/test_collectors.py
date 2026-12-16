import time
import psutil

from specula.collectors import cpu, memory, system

def _boom(*args, **kwargs):
    raise OSError("sensor indisponível")

def test_cpu_collect_returns_valid_percent():
    cpu.prime()
    time.sleep(0.3)
    snap = cpu.collect()
    assert snap.percent_total is not None
    assert 0.0 <= snap.percent_total <= 100.0
    assert snap.percent_per_core is not None
    assert all(0.0 <= v <= 100.0 for v in snap.percent_per_core)

def test_cpu_temperature_failure_does_not_break_other_metrics(monkeypatch):
    monkeypatch.setattr(psutil, "sensors_temperatures", _boom, raising=False)
    cpu.prime()
    time.sleep(0.2)
    snap = cpu.collect()
    assert snap.temperature_c is None
    assert snap.percent_total is not None

def test_cpu_frequency_failure_is_unavailable(monkeypatch):
    monkeypatch.setattr(psutil, "cpu_freq", _boom)
    assert cpu.collect().frequency_mhz is None

def test_memory_collect_is_consistent():
    snap = memory.collect()
    assert snap.total and snap.total > 0
    assert 0 <= snap.available <= snap.total
    assert snap.in_use == snap.total - snap.available
    assert 0.0 <= snap.percent <= 100.0

def test_memory_failure_is_all_unavailable(monkeypatch):
    monkeypatch.setattr(psutil, "virtual_memory", _boom)
    snap = memory.collect()
    assert snap.total is None
    assert snap.percent is None
    assert snap.swap_total is not None

def test_system_info_and_uptime():
    info = system.collect_info()
    assert info.hostname
    assert info.kernel
    assert info.architecture
    assert (system.uptime_seconds() or 0) > 0
