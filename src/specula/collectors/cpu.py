from __future__ import annotations
import os
import psutil
from specula.core.models import CpuSnapshot
from specula.utils.safe import or_none

_SENSOR_NAMES = ("coretemp", "k10temp", "zenpower", "cpu_thermal", "acpitz")
_SENSOR_LABELS = ("Package id 0", "Tctl", "Tdie")

def prime() -> None:
    psutil.cpu_percent(interval=None)
    psutil.cpu_percent(interval=None, percpu=True)

@or_none
def _percent_total() -> float | None:
    return float(psutil.cpu_percent(interval=None))

@or_none
def _percent_per_core() -> tuple[float, ...] | None:
    values = psutil.cpu_percent(interval=None, percpu=True)
    return tuple(float(v) for v in values) or None

@or_none
def _frequency_mhz() -> float | None:
    freq = psutil.cpu_freq()
    if freq is None or not freq.current:
        return None
    return float(freq.current)

@or_none
def _load_average() -> tuple[float, float, float] | None:
    return os.getloadavg()

@or_none
def _temperature_c() -> float | None:
    if not hasattr(psutil, "sensors_temperatures"):
        return None
    sensors = psutil.sensors_temperatures()
    for name in _SENSOR_NAMES:
        entries = sensors.get(name)
        if not entries:
            continue
        for label in _SENSOR_LABELS:
            for entry in entries:
                if entry.label == label:
                    return float(entry.current)
        return float(entries[0].current)
    return None

def collect() -> CpuSnapshot:
    return CpuSnapshot(
        percent_total=_percent_total(),
        percent_per_core=_percent_per_core(),
        frequency_mhz=_frequency_mhz(),
        load_average=_load_average(),
        temperature_c=_temperature_c(),
    )
