"""Группа: seed генератора случайностей."""
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QSpinBox
import random

from .widgets import Group


def build_seed_group(cfg, on_change) -> Group:
    g = Group(
        "🎲 Случайность",
        "Seed = -1 даёт каждый раз новый результат. Любое другое число — повторяемый."
    )

    row = QWidget()
    h = QHBoxLayout(row)
    h.setContentsMargins(0, 0, 0, 0)

    lbl = QLabel("Seed")
    lbl.setMinimumWidth(150)
    h.addWidget(lbl)

    sb = QSpinBox()
    sb.setRange(-1, 2_000_000_000)
    sb.setValue(int(cfg.seed))
    def _h(v):
        cfg.seed = int(v)
        on_change()
    sb.valueChanged.connect(_h)
    h.addWidget(sb, 1)

    btn = QPushButton("🎲")
    btn.setFixedWidth(34)
    btn.setToolTip("Случайный seed")
    def _rand():
        sb.setValue(random.randint(0, 2_000_000_000))
    btn.clicked.connect(_rand)
    h.addWidget(btn)

    g.add(row)
    return g