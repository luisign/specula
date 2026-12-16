from __future__ import annotations
from PySide6.QtWidgets import QGridLayout
from specula.core.models import Snapshot
from specula.ui.pages.base import BasePage
from specula.ui.widgets.metric_card import MetricCard
from specula.ui.widgets.partition_list import PartitionList
from specula.utils.formatting import UNAVAILABLE, format_bytes, format_rate

class StoragePage(BasePage):
    def __init__(self) -> None:
        super().__init__("Storage", "Armazenamento e partições")

        self._usage = MetricCard("Espaço usado")
        self._free = MetricCard("Livre", show_bar=False)
        self._read = MetricCard("Leitura", show_bar=False)
        self._write = MetricCard("Escrita", show_bar=False)

        cards = QGridLayout()
        cards.setSpacing(12)
        for column, card in enumerate((self._usage, self._free, self._read, self._write)):
            cards.addWidget(card, 0, column)
            cards.setColumnStretch(column, 1)
        self.content.addLayout(cards)

        self.add_section("Partições")
        self._partitions = PartitionList()
        self.content.addWidget(self._partitions)
        self.content.addStretch(1)

    def on_snapshot(self, snapshot: Snapshot) -> None:
        st = snapshot.storage

        self._usage.set_percent(st.percent)
        self._usage.set_detail(
            f"{format_bytes(st.used)} de {format_bytes(st.total)}"
            if st.total is not None
            else "Armazenamento " + UNAVAILABLE.lower()
        )

        self._free.set_value(format_bytes(st.free))
        self._free.set_detail("Soma das partições listadas abaixo")

        self._read.set_value(format_rate(st.read_bytes_per_s))
        self._read.set_detail(self._io_detail(st.read_bytes_per_s))
        self._write.set_value(format_rate(st.write_bytes_per_s))
        self._write.set_detail(self._io_detail(st.write_bytes_per_s))

        self._partitions.set_partitions(st.partitions)

    @staticmethod
    def _io_detail(rate: float | None) -> str:
        return "Todos os discos" if rate is not None else "Medindo ou sem suporte do sistema"
