from __future__ import annotations
from PySide6.QtWidgets import QFrame, QScrollArea, QVBoxLayout, QWidget
from specula.core.models import Snapshot, SystemInfo
from specula.ui.theme import make_label

class BasePage(QScrollArea):

    def __init__(self, title: str, subtitle: str = "") -> None:
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)

        body = QWidget()
        self.setWidget(body)
        self.content = QVBoxLayout(body)
        self.content.setContentsMargins(24, 20, 24, 20)
        self.content.setSpacing(14)
        self.content.addWidget(make_label(title, "heading"))
        if subtitle:
            self.content.addWidget(make_label(subtitle, "muted"))

    def add_section(self, title: str) -> None:
        self.content.addWidget(make_label(title.upper(), "section"))

    def on_snapshot(self, snapshot: Snapshot) -> None:
        pass
    
    def on_system_info(self, info: SystemInfo) -> None:
        pass
