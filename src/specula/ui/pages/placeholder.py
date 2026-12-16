from __future__ import annotations
from specula.ui.pages.base import BasePage

class PlaceholderPage(BasePage):
    def __init__(self, title: str, version: str) -> None:
        super().__init__(title, f"Disponível na versão {version}.")
        self.content.addStretch(1)
