from __future__ import annotations
from collections.abc import Sequence
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget
from specula.ui.theme import make_label, mono_font
from specula.utils.formatting import UNAVAILABLE

class KeyValueList(QWidget):
    def __init__(self, rows: Sequence[tuple[str, str]]) -> None:
        super().__init__()
        self._values: dict[str, QLabel] = {}

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        for key, label in rows:
            value = QLabel("—")
            value.setFont(mono_font(10))
            value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            value.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self._values[key] = value

            row = QWidget()
            line = QHBoxLayout(row)
            line.setContentsMargins(0, 7, 0, 7)
            line.addWidget(make_label(label, "muted"))
            line.addStretch(1)
            line.addWidget(value)
            outer.addWidget(row)

            divider = QFrame()
            divider.setObjectName("divider")
            outer.addWidget(divider)

    def set_value(self, key: str, text: str | None) -> None:
        self._values[key].setText(text if text else UNAVAILABLE)
