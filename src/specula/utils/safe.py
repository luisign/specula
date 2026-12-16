from __future__ import annotations

import functools
import logging
from collections.abc import Callable
from typing import TypeVar

log = logging.getLogger("specula")

T = TypeVar("T")

def or_none(func: Callable[..., T]) -> Callable[..., T | None]:

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception:
            log.debug("Falha ao ler %s", func.__name__, exc_info=True)
            return None

    return wrapper


def call_or(func: Callable[[], T], fallback: T) -> T:
    try:
        return func()
    except Exception:
        log.exception("Coletor %s falhou", getattr(func, "__qualname__", func))
        return fallback
