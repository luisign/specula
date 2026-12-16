from specula.utils.formatting import (
    UNAVAILABLE,
    format_bytes,
    format_frequency,
    format_percent,
    format_temperature,
    format_uptime,
)

def test_bytes_units():
    assert format_bytes(0) == "0 B"
    assert format_bytes(512) == "512 B"
    assert format_bytes(1024) == "1,0 KiB"
    assert format_bytes(8 * 1024**3) == "8,0 GiB"
    assert format_bytes(1536 * 1024**2) == "1,5 GiB"

def test_bytes_unavailable():
    assert format_bytes(None) == UNAVAILABLE
    assert format_bytes(-1) == UNAVAILABLE

def test_percent():
    assert format_percent(45.26) == "45,3%"
    assert format_percent(0) == "0,0%"
    assert format_percent(None) == UNAVAILABLE

def test_frequency():
    assert format_frequency(3200) == "3,20 GHz"
    assert format_frequency(800) == "800 MHz"
    assert format_frequency(None) == UNAVAILABLE
    assert format_frequency(0) == UNAVAILABLE

def test_temperature():
    assert format_temperature(54.4) == "54 °C"
    assert format_temperature(None) == UNAVAILABLE

def test_uptime():
    assert format_uptime(59) == "0min"
    assert format_uptime(5 * 3600 + 7 * 60) == "5h 07min"
    assert format_uptime(2 * 86400 + 3 * 3600 + 4 * 60) == "2d 3h 04min"
    assert format_uptime(None) == UNAVAILABLE
