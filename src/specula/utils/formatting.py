from __future__ import annotations

UNAVAILABLE = "Indisponível"

_BYTE_UNITS = ("B", "KiB", "MiB", "GiB", "TiB", "PiB")

def format_number(value: float | None, decimals: int = 1) -> str:
    if value is None:
        return UNAVAILABLE
    return f"{value:.{decimals}f}".replace(".", ",")

def format_text(value: str | None) -> str:
    return value if value else UNAVAILABLE

def format_count(value: int | None) -> str:
    return UNAVAILABLE if value is None else str(value)

def format_percent(value: float | None, decimals: int = 1) -> str:
    if value is None:
        return UNAVAILABLE
    return f"{format_number(value, decimals)}%"

def format_bytes(value: int | float | None, decimals: int = 1) -> str:
    if value is None or value < 0:
        return UNAVAILABLE
    size = float(value)
    for unit in _BYTE_UNITS:
        if size < 1024 or unit == _BYTE_UNITS[-1]:
            break
        size /= 1024
    if unit == "B":
        return f"{int(size)} B"
    return f"{format_number(size, decimals)} {unit}"

def format_rate(bytes_per_second: float | None, decimals: int = 1) -> str:
    if bytes_per_second is None or bytes_per_second < 0:
        return UNAVAILABLE
    return f"{format_bytes(bytes_per_second, decimals)}/s"


def format_frequency(mhz: float | None) -> str:
    if mhz is None or mhz <= 0:
        return UNAVAILABLE
    if mhz >= 1000:
        return f"{format_number(mhz / 1000, 2)} GHz"
    return f"{format_number(mhz, 0)} MHz"

def format_temperature(celsius: float | None) -> str:
    if celsius is None:
        return UNAVAILABLE
    return f"{format_number(celsius, 0)} °C"

def format_uptime(seconds: float | None) -> str:
    if seconds is None or seconds < 0:
        return UNAVAILABLE
    total = int(seconds)
    days, rest = divmod(total, 86400)
    hours, rest = divmod(rest, 3600)
    minutes = rest // 60
    if days:
        return f"{days}d {hours}h {minutes:02d}min"
    if hours:
        return f"{hours}h {minutes:02d}min"
    return f"{minutes}min"
