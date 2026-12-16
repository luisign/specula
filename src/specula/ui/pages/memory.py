from __future__ import annotations
from PySide6.QtWidgets import QGridLayout
from specula.core.models import Snapshot
from specula.ui.pages.base import BasePage
from specula.ui.theme import make_label
from specula.ui.widgets.key_value_list import KeyValueList
from specula.ui.widgets.metric_card import MetricCard
from specula.ui.widgets.metric_chart import MetricChart
from specula.utils.formatting import UNAVAILABLE, format_bytes

class MemoryPage(BasePage):
    def __init__(self) -> None:
        super().__init__("Memory", "Memória RAM e swap")

        self._ram = MetricCard("RAM em uso")
        self._available = MetricCard("Disponível", show_bar=False)
        self._swap = MetricCard("Swap")

        cards = QGridLayout()
        cards.setSpacing(12)
        for column, card in enumerate((self._ram, self._available, self._swap)):
            cards.addWidget(card, 0, column)
            cards.setColumnStretch(column, 1)
        self.content.addLayout(cards)

        self.add_section("RAM em uso — últimos 60 s")
        self._chart = MetricChart(seconds=60, y_max=100.0, unit="%")
        self.content.addWidget(self._chart)

        self.add_section("Detalhes")
        self._details = KeyValueList(
            [
                ("total", "Total"),
                ("in_use", "Em uso (total − disponível)"),
                ("available", "Disponível"),
                ("free", "Livre"),
                ("cached", "Cache"),
                ("buffers", "Buffers"),
                ("swap_total", "Swap total"),
                ("swap_used", "Swap usada"),
            ]
        )
        self.content.addWidget(self._details)

        self.content.addWidget(
            make_label(
                "Disponível é o que novos programas podem usar, incluindo cache que o "
                "sistema libera sob demanda. Livre é só a parte que ninguém ocupa; "
                "num sistema ligado há tempo ela costuma ser pequena, e isso é normal.",
                "muted",
                wrap=True,
            )
        )
        self.content.addStretch(1)

    def on_snapshot(self, snapshot: Snapshot) -> None:
        mem = snapshot.memory

        self._ram.set_percent(mem.percent)
        self._ram.set_detail(
            f"{format_bytes(mem.in_use)} de {format_bytes(mem.total)}"
            if mem.total is not None
            else "Memória " + UNAVAILABLE.lower()
        )
        self._chart.push(mem.percent)

        self._available.set_value(format_bytes(mem.available))
        self._available.set_detail("Pode ser usada sem recorrer ao swap")

        if mem.swap_total is None:
            self._swap.set_percent(None)
            self._swap.set_detail("Swap " + UNAVAILABLE.lower())
        elif mem.swap_total == 0:
            self._swap.set_value("Sem swap")
            self._swap.set_bar(None)
            self._swap.set_detail("Nenhuma área de swap configurada")
        else:
            self._swap.set_percent(mem.swap_percent)
            self._swap.set_detail(
                f"{format_bytes(mem.swap_used)} de {format_bytes(mem.swap_total)}"
            )

        self._details.set_value("total", format_bytes(mem.total))
        self._details.set_value("in_use", format_bytes(mem.in_use))
        self._details.set_value("available", format_bytes(mem.available))
        self._details.set_value("free", format_bytes(mem.free))
        self._details.set_value("cached", format_bytes(mem.cached))
        self._details.set_value("buffers", format_bytes(mem.buffers))
        self._details.set_value("swap_total", format_bytes(mem.swap_total))
        self._details.set_value("swap_used", format_bytes(mem.swap_used))
