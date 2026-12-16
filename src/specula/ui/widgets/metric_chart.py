from __future__ import annotations
from collections import deque
import pyqtgraph as pg
from PySide6.QtWidgets import QVBoxLayout, QWidget
from specula.ui.theme import BG, BORDER, TEXT, TEXT_MUTED

pg.setConfigOptions(antialias=True)

class MetricChart(QWidget):
    def __init__(self, *, seconds: int = 60, y_max: float = 100.0, unit: str = "%") -> None:
        super().__init__()
        self._values: deque[float] = deque(maxlen=seconds)

        plot = pg.PlotWidget(background=BG)
        plot.setMenuEnabled(False)
        plot.setMouseEnabled(x=False, y=False)
        plot.hideButtons()
        plot.setFixedHeight(180)
        plot.setYRange(-4, y_max + 4, padding=0)
        plot.setXRange(-(seconds - 1) - 4, 4, padding=0)
        plot.showGrid(x=False, y=True, alpha=0.25)

        item = plot.getPlotItem()
        for name in ("left", "bottom"):
            axis = item.getAxis(name)
            axis.setPen(pg.mkPen(BORDER))
            axis.setTextPen(pg.mkPen(TEXT_MUTED))
        item.getAxis("left").setTicks(
            [[(0, f"0{unit}"), (y_max / 2, f"{y_max / 2:g}{unit}"), (y_max, f"{y_max:g}{unit}")]]
        )
        item.getAxis("bottom").setTicks(
            [
                [
                    (-(seconds - 1), f"-{seconds} s"),
                    (-(seconds - 1) / 2, f"-{seconds // 2} s"),
                    (0, "agora"),
                ]
            ]
        )

        self._curve = plot.plot(
            pen=pg.mkPen(TEXT, width=1.5),
            brush=pg.mkBrush(BORDER),
            fillLevel=0,
            connect="finite",
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(plot)

    def push(self, value: float | None) -> None:
        self._values.append(float("nan") if value is None else float(value))
        count = len(self._values)
        xs = list(range(-(count - 1), 1))
        self._curve.setData(xs, list(self._values))
