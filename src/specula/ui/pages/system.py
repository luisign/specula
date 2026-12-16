from __future__ import annotations
from specula.core.models import Snapshot, SystemInfo
from specula.ui.pages.base import BasePage
from specula.ui.widgets.key_value_list import KeyValueList
from specula.utils.formatting import (
    format_bytes,
    format_count,
    format_text,
    format_uptime,
)

class SystemPage(BasePage):
    def __init__(self) -> None:
        super().__init__("System", "Sistema operacional e hardware")

        self.add_section("Sistema operacional")
        self._os = KeyValueList(
            [
                ("distro", "Distribuição"),
                ("kernel", "Kernel"),
                ("architecture", "Arquitetura"),
                ("hostname", "Hostname"),
                ("uptime", "Tempo ligado"),
            ]
        )
        self.content.addWidget(self._os)

        self.add_section("Hardware")
        self._hardware = KeyValueList(
            [
                ("cpu_model", "Processador"),
                ("physical", "Núcleos físicos"),
                ("logical", "Núcleos lógicos"),
                ("memory_total", "Memória total"),
            ]
        )
        self.content.addWidget(self._hardware)
        self.content.addStretch(1)

    def on_snapshot(self, snapshot: Snapshot) -> None:
        self._os.set_value("uptime", format_uptime(snapshot.uptime_seconds))

    def on_system_info(self, info: SystemInfo) -> None:
        self._os.set_value("distro", format_text(info.distro))
        self._os.set_value("kernel", format_text(info.kernel))
        self._os.set_value("architecture", format_text(info.architecture))
        self._os.set_value("hostname", format_text(info.hostname))
        self._hardware.set_value("cpu_model", format_text(info.cpu_model))
        self._hardware.set_value("physical", format_count(info.physical_cores))
        self._hardware.set_value("logical", format_count(info.logical_cores))
        self._hardware.set_value("memory_total", format_bytes(info.memory_total))
