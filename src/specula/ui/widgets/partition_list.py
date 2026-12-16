from __future__ import annotations
from collections.abc import Sequence
from PySide6.QtWidgets import QFrame, QHBoxLayout, QProgressBar, QVBoxLayout, QWidget
from specula.core.models import PartitionInfo
from specula.ui.theme import make_label, mono_font
from specula.utils.formatting import UNAVAILABLE, format_bytes, format_percent

class _PartitionRow(QFrame):
    def __init__(self, mountpoint: str) -> None:
        super().__init__()
        self.setObjectName("card")

        self._mountpoint = make_label(mountpoint)
        self._mountpoint.setFont(mono_font(11))
        self._percent = make_label("—")
        self._percent.setFont(mono_font(11))
        self._info = make_label("", "muted", wrap=True)
        self._bar = QProgressBar()
        self._bar.setRange(0, 1000)
        self._bar.setTextVisible(False)
        self._usage = make_label("", "muted", wrap=True)

        header = QHBoxLayout()
        header.addWidget(self._mountpoint)
        header.addStretch(1)
        header.addWidget(self._percent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)
        layout.addLayout(header)
        layout.addWidget(self._info)
        layout.addWidget(self._bar)
        layout.addWidget(self._usage)

    def update_from(self, part: PartitionInfo) -> None:
        details = [part.device or UNAVAILABLE, part.fstype or UNAVAILABLE]
        self._info.setText(" · ".join(details))

        self._percent.setText(format_percent(part.percent))
        if part.percent is None:
            self._bar.setValue(0)
        else:
            self._bar.setValue(round(max(0.0, min(100.0, part.percent)) * 10))

        if part.total is None:
            self._usage.setText("Não foi possível ler o uso desta partição")
        else:
            self._usage.setText(
                f"{format_bytes(part.used)} usados de {format_bytes(part.total)}"
                f" · {format_bytes(part.free)} livres"
            )

class PartitionList(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._rows: dict[str, _PartitionRow] = {}

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(10)

        self._empty = make_label(UNAVAILABLE, "muted")
        self._layout.addWidget(self._empty)

    def set_partitions(self, partitions: Sequence[PartitionInfo] | None) -> None:
        if partitions is None:
            self._empty.setText("Partições indisponíveis")
        elif not partitions:
            self._empty.setText("Nenhuma partição relevante encontrada")
        self._empty.setVisible(not partitions)

        wanted = [p.mountpoint for p in partitions or ()]
        for mountpoint in [m for m in self._rows if m not in wanted]:
            self._rows.pop(mountpoint).deleteLater()

        for position, part in enumerate(partitions or ()):
            row = self._rows.get(part.mountpoint)
            if row is None:
                row = _PartitionRow(part.mountpoint)
                self._rows[part.mountpoint] = row
                self._layout.insertWidget(position, row)
            row.update_from(part)
