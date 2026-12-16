from __future__ import annotations
from PySide6.QtWidgets import QGridLayout
from specula.core.models import Snapshot, SystemInfo
from specula.ui.pages.base import BasePage
from specula.ui.widgets.core_bars import CoreBars
from specula.ui.widgets.key_value_list import KeyValueList
from specula.ui.widgets.metric_card import MetricCard
from specula.ui.widgets.metric_chart import MetricChart
from specula.utils.formatting import (
    UNAVAILABLE,
    format_count,
    format_frequency,
    format_number,
    format_temperature,
    format_text,
)

class CpuPage(BasePage):
    def __init__(self) -> None:
        super().__init__("CPU", "Utilização, frequência e características do processador")

        self._usage = MetricCard("Utilização")
        self._freq = MetricCard("Frequência", show_bar=False)
        self._temp = MetricCard("Temperatura", show_bar=False)
        self._load = MetricCard("Load average · 1 min", show_bar=False)

        cards = QGridLayout()
        cards.setSpacing(12)
        for column, card in enumerate((self._usage, self._freq, self._temp, self._load)):
            cards.addWidget(card, 0, column)
            cards.setColumnStretch(column, 1)
        self.content.addLayout(cards)

        self.add_section("Utilização — últimos 60 s")
        self._chart = MetricChart(seconds=60, y_max=100.0, unit="%")
        self.content.addWidget(self._chart)

        self.add_section("Por núcleo lógico")
        self._cores = CoreBars(columns=2)
        self.content.addWidget(self._cores)

        self.add_section("Detalhes")
        self._details = KeyValueList(
            [
                ("model", "Modelo"),
                ("architecture", "Arquitetura"),
                ("physical", "Núcleos físicos"),
                ("logical", "Núcleos lógicos"),
            ]
        )
        self.content.addWidget(self._details)
        self.content.addStretch(1)

    def on_snapshot(self, snapshot: Snapshot) -> None:
        cpu = snapshot.cpu

        self._usage.set_percent(cpu.percent_total)
        self._usage.set_detail("Média de todos os núcleos")
        self._chart.push(cpu.percent_total)
        self._cores.update_values(cpu.percent_per_core)

        self._freq.set_value(format_frequency(cpu.frequency_mhz))
        self._freq.set_detail(
            "Frequência atual" if cpu.frequency_mhz else "O sistema não informa a frequência"
        )

        self._temp.set_value(format_temperature(cpu.temperature_c))
        self._temp.set_detail(
            "Sensor da CPU" if cpu.temperature_c is not None else "O sistema não expõe este sensor"
        )

        if cpu.load_average is None:
            self._load.set_value(UNAVAILABLE)
            self._load.set_detail("Não disponível neste sistema")
        else:
            one, five, fifteen = cpu.load_average
            self._load.set_value(format_number(one, 2))
            self._load.set_detail(
                f"5 min: {format_number(five, 2)} · 15 min: {format_number(fifteen, 2)}"
            )

    def on_system_info(self, info: SystemInfo) -> None:
        self._details.set_value("model", format_text(info.cpu_model))
        self._details.set_value("architecture", format_text(info.architecture))
        self._details.set_value("physical", format_count(info.physical_cores))
        self._details.set_value("logical", format_count(info.logical_cores))
