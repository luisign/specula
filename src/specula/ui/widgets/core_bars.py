from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QLabel, QProgressBar, QWidget
from specula.ui.theme import make_label, mono_font
from specula.utils.formatting import UNAVAILABLE, format_percent

class CoreBars(QWidget):
    def __init__(self, *, columns: int = 2) -> None:
        super().__init__()
        self._columns = columns
        self._rows: list[tuple[QProgressBar, QLabel]] = []

        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setHorizontalSpacing(12)
        self._grid.setVerticalSpacing(8)
        for col in range(columns):
            self._grid.setColumnStretch(col * 3 + 1, 1)

        self._unavailable = make_label("Uso por núcleo " + UNAVAILABLE.lower(), "muted")
        self._unavailable.hide()
        self._grid.addWidget(self._unavailable, 0, 0, 1, columns * 3)

    def _ensure_rows(self, count: int) -> None:
        while len(self._rows) < count:
            index = len(self._rows)
            row, col = divmod(index, self._columns)
            base = col * 3

            bar = QProgressBar()
            bar.setRange(0, 1000)
            bar.setTextVisible(False)
            percent = make_label("—")
            percent.setFont(mono_font(10))
            percent.setMinimumWidth(64)
            percent.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

            self._grid.addWidget(make_label(f"CPU {index}", "muted"), row + 1, base)
            self._grid.addWidget(bar, row + 1, base + 1)
            self._grid.addWidget(percent, row + 1, base + 2)
            self._rows.append((bar, percent))

    def update_values(self, values: tuple[float, ...] | None) -> None:
        self._unavailable.setVisible(values is None)
        if values is None:
            return
        self._ensure_rows(len(values))
        for (bar, percent), value in zip(self._rows, values):
            bar.setValue(round(max(0.0, min(100.0, value)) * 10))
            percent.setText(format_percent(value))
