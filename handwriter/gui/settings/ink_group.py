"""Группа: чернила — цвет, вариация, нажим, выцветание, кляксы."""
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel

from .widgets import (
    Group, make_int, make_float, ColorButton,
)


def build_ink_group(cfg, on_change) -> Group:
    g = Group(
        "🖊 Чернила",
        "Цвет ручки и его естественные вариации, нажим, выцветание, случайные кляксы."
    )
    I = cfg.ink

    # ----- список цветов -----
    g.add_subtitle("Палитра чернил (выбирается случайно для каждой строки)")
    palette = _PaletteWidget(I, on_change)
    g.add(palette)

    g.add_separator()
    g.add_subtitle("Вариации")
    g.add(make_int(  "Разброс RGB",       I.variation,
                     lambda v: setattr(I, "variation", v), on_change,
                     minimum=0, maximum=80))
    g.add(make_float("Шанс нажима",       I.pressure_chance,
                     lambda v: setattr(I, "pressure_chance", v), on_change,
                     minimum=0, maximum=1, step=0.01, decimals=2))
    g.add(make_float("Смещение нажима",   I.pressure_offset,
                     lambda v: setattr(I, "pressure_offset", v), on_change,
                     minimum=0, maximum=5, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Шанс выцветания",   I.fade_chance,
                     lambda v: setattr(I, "fade_chance", v), on_change,
                     minimum=0, maximum=1, step=0.01, decimals=2))
    g.add(make_int(  "Альфа выцветания",  I.fade_alpha,
                     lambda v: setattr(I, "fade_alpha", v), on_change,
                     minimum=0, maximum=255))
    g.add(make_float("Шанс кляксы",       I.smudge_chance,
                     lambda v: setattr(I, "smudge_chance", v), on_change,
                     minimum=0, maximum=0.1, step=0.001, decimals=4))
    return g


class _PaletteWidget(QWidget):
    """Виджет управления списком цветов чернил."""

    def __init__(self, ink_cfg, on_change):
        super().__init__()
        self.ink = ink_cfg
        self.on_change = on_change
        self._h = QHBoxLayout(self)
        self._h.setContentsMargins(0, 0, 0, 0)
        self._h.setSpacing(4)
        self._rebuild()

    def _rebuild(self):
        # чистим
        while self._h.count():
            item = self._h.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        for i, color in enumerate(self.ink.colors):
            btn = ColorButton(color, lambda c, idx=i: self._set(idx, c))
            self._h.addWidget(btn)

        add = QPushButton("+")
        add.setFixedSize(28, 22)
        add.clicked.connect(self._add)
        self._h.addWidget(add)

        rm = QPushButton("−")
        rm.setFixedSize(28, 22)
        rm.clicked.connect(self._remove)
        rm.setEnabled(len(self.ink.colors) > 1)
        self._h.addWidget(rm)

        self._h.addStretch(1)

    def _set(self, idx, color):
        self.ink.colors[idx] = color
        self.on_change()

    def _add(self):
        # дублируем последний, чтобы было что редактировать
        self.ink.colors.append(self.ink.colors[-1])
        self._rebuild()
        self.on_change()

    def _remove(self):
        if len(self.ink.colors) > 1:
            self.ink.colors.pop()
            self._rebuild()
            self.on_change()