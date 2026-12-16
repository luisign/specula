from __future__ import annotations
from collections.abc import Sequence
from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import QFrame, QListWidget, QListWidgetItem, QVBoxLayout
from specula.ui.sections import Section
from specula.ui.theme import make_label

class Sidebar(QFrame):
    section_changed = Signal(int)

    def __init__(self, sections: Sequence[Section]) -> None:
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(200)

        self._list = QListWidget()
        for section in sections:
            if section.enabled:
                item = QListWidgetItem(section.title)
            else:
                item = QListWidgetItem(f"{section.title}  ({section.available_in})")
                item.setFlags(Qt.ItemFlag.NoItemFlags)
                item.setToolTip(f"Disponível na versão {section.available_in}")
            item.setSizeHint(QSize(0, 36))
            self._list.addItem(item)
        self._list.currentRowChanged.connect(self.section_changed)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 12)
        layout.setSpacing(2)
        brand = make_label("Specula", "brand")
        brand.setContentsMargins(18, 0, 0, 0)
        tagline = make_label("Observe your system.", "muted")
        tagline.setContentsMargins(18, 0, 0, 12)
        layout.addWidget(brand)
        layout.addWidget(tagline)
        layout.addWidget(self._list, 1)

    def select(self, index: int) -> None:
        self._list.setCurrentRow(index)
        self._list.setFocus()
