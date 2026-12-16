from __future__ import annotations
from PySide6.QtWidgets import QFrame, QProgressBar, QVBoxLayout
from specula.ui.theme import make_label, mono_font
from specula.utils.formatting import UNAVAILABLE, format_percent

class MetricCard(QFrame):
    def __init__(self, title: str, *, show_bar: bool = True) -> None:
        super().__init__()
        self.setObjectName("card")

        self._title = make_label(title.upper(), "title")
        self._value = make_label("—")
        self._detail = make_label("", "muted", wrap=True)
        self._bar = QProgressBar()
        self._bar.setRange(0, 1000)
        self._bar.setTextVisible(False)
        self._bar.setVisible(show_bar)

        self._big_font = mono_font(22)
        self._small_font = mono_font(12)
        self._value.setFont(self._big_font)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)
        layout.addWidget(self._title)
        layout.addWidget(self._value)
        layout.addWidget(self._bar)
        layout.addWidget(self._detail)
        layout.addStretch(1)

    def set_value(self, text: str) -> None:
        self._value.setText(text)
        self._value.setFont(self._small_font if text == UNAVAILABLE else self._big_font)

    def set_detail(self, text: str) -> None:
        self._detail.setText(text)

    def set_bar(self, percent: float | None) -> None:
        self._bar.setValue(0 if percent is None else round(max(0.0, min(100.0, percent)) * 10))

    def set_percent(self, percent: float | None) -> None:
        self.set_value(format_percent(percent))
        self.set_bar(percent)
