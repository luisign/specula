from __future__ import annotations
from PySide6.QtWidgets import QGridLayout
from specula.core.models import Snapshot, SystemInfo
from specula.ui.pages.base import BasePage
from specula.ui.widgets.key_value_list import KeyValueList
from specula.ui.widgets.metric_card import MetricCard
from specula.utils.formatting import (
    UNAVAILABLE,
    format_bytes,
    format_frequency,
    format_temperature,
    format_text,
    format_uptime,
)

class OverviewPage(BasePage):
    def __init__(self) -> None:
        super().__init__("Overview", "Estado atual do computador")

        self._cpu = MetricCard("CPU")
        self._ram = MetricCard("Memória RAM")
        self._temp = MetricCard("Temperatura da CPU", show_bar=False)
        self._uptime = MetricCard("Tempo ligado", show_bar=False)
        self._storage = MetricCard("Armazenamento")

        grid = QGridLayout()
        grid.setSpacing(12)
        grid.addWidget(self._cpu, 0, 0)
        grid.addWidget(self._ram, 0, 1)
        grid.addWidget(self._temp, 1, 0)
        grid.addWidget(self._uptime, 1, 1)
        grid.addWidget(self._storage, 2, 0)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        self.content.addLayout(grid)

        self.add_section("Sistema")
        self._system = KeyValueList(
            [
                ("distro", "Distribuição"),
                ("kernel", "Kernel"),
                ("hostname", "Hostname"),
                ("cpu_model", "Processador"),
                ("architecture", "Arquitetura"),
            ]
        )
        self.content.addWidget(self._system)
        self.content.addStretch(1)

    def on_snapshot(self, snapshot: Snapshot) -> None:
        cpu, mem = snapshot.cpu, snapshot.memory

        self._cpu.set_percent(cpu.percent_total)
        self._cpu.set_detail(f"Frequência: {format_frequency(cpu.frequency_mhz)}")

        self._ram.set_percent(mem.percent)
        if mem.total is None:
            self._ram.set_detail("Memória " + UNAVAILABLE.lower())
        else:
            self._ram.set_detail(
                f"{format_bytes(mem.in_use)} de {format_bytes(mem.total)} em uso"
                f" · disponível: {format_bytes(mem.available)}"
            )

        st = snapshot.storage
        self._storage.set_percent(st.percent)
        self._storage.set_detail(
            f"{format_bytes(st.used)} de {format_bytes(st.total)} em uso"
            if st.total is not None
            else "Armazenamento " + UNAVAILABLE.lower()
        )

        self._temp.set_value(format_temperature(cpu.temperature_c))
        self._temp.set_detail(
            "Sensor da CPU" if cpu.temperature_c is not None else "O sistema não expõe este sensor"
        )

        self._uptime.set_value(format_uptime(snapshot.uptime_seconds))
        self._uptime.set_detail("Desde a última inicialização")

    def on_system_info(self, info: SystemInfo) -> None:
        self._system.set_value("distro", format_text(info.distro))
        self._system.set_value("kernel", format_text(info.kernel))
        self._system.set_value("hostname", format_text(info.hostname))
        self._system.set_value("cpu_model", format_text(info.cpu_model))
        self._system.set_value("architecture", format_text(info.architecture))
