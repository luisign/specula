import time
from PySide6.QtWidgets import QLabel
from specula.core.models import CpuSnapshot, MemorySnapshot, Snapshot, SystemInfo
from specula.core.monitor import Monitor
from specula.ui.main_window import MainWindow
from specula.utils.formatting import UNAVAILABLE

def _texts(window) -> list[str]:
    return [label.text() for label in window.findChildren(QLabel)]

def test_window_handles_unavailable_metrics(qapp):
    monitor = Monitor()
    window = MainWindow(monitor)

    monitor.system_info_ready.emit(SystemInfo())
    monitor.snapshot_ready.emit(
        Snapshot(
            timestamp=time.time(),
            cpu=CpuSnapshot(percent_total=12.5, percent_per_core=None),
            memory=MemorySnapshot(),
            uptime_seconds=None,
        )
    )
    qapp.processEvents()

    texts = _texts(window)
    assert UNAVAILABLE in texts
    assert "12,5%" in texts

def test_window_shows_real_values(qapp):
    monitor = Monitor()
    window = MainWindow(monitor)

    monitor.snapshot_ready.emit(
        Snapshot(
            timestamp=time.time(),
            cpu=CpuSnapshot(
                percent_total=50.0,
                percent_per_core=(40.0, 60.0),
                frequency_mhz=3200.0,
                load_average=(1.0, 0.5, 0.25),
                temperature_c=55.0,
            ),
            memory=MemorySnapshot(
                total=8 * 1024**3,
                in_use=2 * 1024**3,
                available=6 * 1024**3,
                free=1 * 1024**3,
                percent=25.0,
                swap_total=0,
                swap_used=0,
            ),
            uptime_seconds=3700,
        )
    )
    qapp.processEvents()

    texts = _texts(window)
    assert "50,0%" in texts
    assert "3,20 GHz" in texts
    assert "55 °C" in texts
    assert "Sem swap" in texts
    assert "1h 01min" in texts

def test_chart_draws_gap_for_unavailable_values(qapp):
    from specula.ui.widgets.metric_chart import MetricChart

    chart = MetricChart(seconds=10)
    for value in (10.0, 20.0, None, None, 40.0, 50.0):
        chart.push(value)
    chart.resize(400, 200)
    assert not chart.grab().isNull()
