from __future__ import annotations
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication
from PySide6.QtWidgets import QLabel

BG = "#000000"
SURFACE = "#111111"
BORDER = "#333333"
TEXT_MUTED = "#888888"
TEXT = "#FFFFFF"

STYLESHEET = f"""
QWidget {{
    background-color: {BG};
    color: {TEXT};
}}
QLabel {{ background: transparent; }}
QLabel[role="muted"] {{ color: {TEXT_MUTED}; }}
QLabel[role="title"] {{ color: {TEXT_MUTED}; font-size: 11px; }}
QLabel[role="section"] {{ color: {TEXT_MUTED}; font-size: 11px; }}
QLabel[role="heading"] {{ font-size: 22px; font-weight: 600; }}
QLabel[role="brand"] {{ font-size: 20px; font-weight: 600; }}

QFrame#card {{
    background-color: {SURFACE};
    border: 1px solid {BORDER};
}}
QFrame#divider {{
    background-color: {BORDER};
    border: none;
    min-height: 1px;
    max-height: 1px;
}}
QFrame#sidebar {{
    border: none;
    border-right: 1px solid {BORDER};
}}

QProgressBar {{
    background-color: {BORDER};
    border: none;
    min-height: 4px;
    max-height: 4px;
}}
QProgressBar::chunk {{ background-color: {TEXT}; }}

QListWidget {{ border: none; }}
QListWidget::item {{
    padding: 8px 16px;
    border-left: 2px solid transparent;
}}
QListWidget::item:hover {{ background-color: {SURFACE}; }}
QListWidget::item:selected {{
    background-color: {SURFACE};
    border-left: 2px solid {TEXT};
    color: {TEXT};
}}
QListWidget::item:disabled {{ color: {TEXT_MUTED}; }}

QScrollArea {{ border: none; }}
QScrollBar:vertical {{ background: {BG}; width: 8px; margin: 0; }}
QScrollBar::handle:vertical {{ background: {BORDER}; min-height: 24px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QToolTip {{
    background-color: {SURFACE};
    color: {TEXT};
    border: 1px solid {BORDER};
}}
"""

def mono_font(point_size: int = 11) -> QFont:
    font = QFont(QApplication.font())
    font.setPointSize(point_size)
    return font

def make_label(text: str = "", role: str | None = None, *, wrap: bool = False) -> QLabel:
    label = QLabel(text)
    if role:
        label.setProperty("role", role)
    label.setWordWrap(wrap)
    return label
