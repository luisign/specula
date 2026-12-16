from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass
from specula.ui.pages.base import BasePage
from specula.ui.pages.cpu import CpuPage
from specula.ui.pages.memory import MemoryPage
from specula.ui.pages.overview import OverviewPage
from specula.ui.pages.placeholder import PlaceholderPage
from specula.ui.pages.storage import StoragePage
from specula.ui.pages.system import SystemPage

@dataclass(frozen=True)
class Section:
    title: str
    factory: Callable[[], BasePage]
    available_in: str | None = None

    @property
    def enabled(self) -> bool:
        return self.available_in is None

SECTIONS: list[Section] = [
    Section("Overview", OverviewPage),
    Section("CPU", CpuPage),
    Section("Memory", MemoryPage),
    Section("Processes", lambda: PlaceholderPage("Processes", "0.2"), "0.2"),
    Section("Storage", StoragePage),
    Section("Network", lambda: PlaceholderPage("Network", "0.3"), "0.3"),
    Section("Battery", lambda: PlaceholderPage("Battery", "0.2"), "0.2"),
    Section("System", SystemPage),
]
