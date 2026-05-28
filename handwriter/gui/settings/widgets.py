"""Общие виджеты и фабрики полей для панели настроек.

Каждая фабрика _make_* возвращает виджет, который сам синхронизирован
с конфигом: при изменении пользователем сразу пишет значение обратно
через переданный `setter` и эмитит общий сигнал `on_change`.
"""
from typing import Callable, Optional, Sequence, Tuple

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QSpinBox, QDoubleSpinBox, QCheckBox, QComboBox, QPushButton,
    QColorDialog, QWidget, QHBoxLayout, QLabel, QVBoxLayout, QGroupBox,
    QFrame,
)


# ============================================================
#   ЦВЕТ
# ============================================================
class ColorButton(QPushButton):
    """Кнопка-квадратик с цветом. По клику открывает диалог выбора."""

    def __init__(self, color: Tuple[int, int, int],
                 on_change: Callable[[Tuple[int, int, int]], None]):
        super().__init__()
        self.setFixedSize(32, 22)
        self._on_change = on_change
        self.set_color(color)
        self.clicked.connect(self._pick)

    def set_color(self, color: Tuple[int, int, int]):
        self._color = color
        self.setStyleSheet(
            f"QPushButton {{ background-color: rgb{color}; "
            f"border: 1px solid #888; }}"
        )

    def _pick(self):
        # parent=None — диалог никак не наследует стили кнопки
        c = QColorDialog.getColor(QColor(*self._color), None, "Выбор цвета")
        if c.isValid():
            new_color = (c.red(), c.green(), c.blue())
            self.set_color(new_color)
            self._on_change(new_color)

# ============================================================
#   ФАБРИКИ ПОЛЕЙ
# ============================================================
def _row(label: str, widget: QWidget) -> QWidget:
    """Стандартная строка «лейбл — поле»."""
    box = QWidget()
    h = QHBoxLayout(box)
    h.setContentsMargins(0, 0, 0, 0)
    lbl = QLabel(label)
    lbl.setMinimumWidth(150)
    h.addWidget(lbl)
    h.addWidget(widget, 1)
    return box


def make_int(
    label: str,
    value: int,
    setter: Callable[[int], None],
    on_change: Callable[[], None],
    minimum: int = 0,
    maximum: int = 10000,
    suffix: str = "",
    step: int = 1,
) -> QWidget:
    sb = QSpinBox()
    sb.setRange(minimum, maximum)
    sb.setSingleStep(step)
    sb.setValue(int(value))
    if suffix:
        sb.setSuffix(f" {suffix}")
    def _h(v):
        setter(int(v))
        on_change()
    sb.valueChanged.connect(_h)
    return _row(label, sb)


def make_float(
    label: str,
    value: float,
    setter: Callable[[float], None],
    on_change: Callable[[], None],
    minimum: float = 0.0,
    maximum: float = 10000.0,
    suffix: str = "",
    step: float = 0.1,
    decimals: int = 2,
) -> QWidget:
    sb = QDoubleSpinBox()
    sb.setRange(minimum, maximum)
    sb.setSingleStep(step)
    sb.setDecimals(decimals)
    sb.setValue(float(value))
    if suffix:
        sb.setSuffix(f" {suffix}")
    def _h(v):
        setter(float(v))
        on_change()
    sb.valueChanged.connect(_h)
    return _row(label, sb)


def make_check(
    label: str,
    value: bool,
    setter: Callable[[bool], None],
    on_change: Callable[[], None],
) -> QWidget:
    cb = QCheckBox(label)
    cb.setChecked(bool(value))
    def _h(v):
        setter(bool(v))
        on_change()
    cb.toggled.connect(_h)
    return cb


def make_combo(
    label: str,
    value: str,
    options: Sequence[Tuple[str, str]],   # [(value, display_label)]
    setter: Callable[[str], None],
    on_change: Callable[[], None],
) -> QWidget:
    cb = QComboBox()
    for v, lbl in options:
        cb.addItem(lbl, userData=v)
    # выставляем текущее
    for i in range(cb.count()):
        if cb.itemData(i) == value:
            cb.setCurrentIndex(i)
            break
    def _h(_idx):
        setter(cb.currentData())
        on_change()
    cb.currentIndexChanged.connect(_h)
    return _row(label, cb)


def make_color(
    label: str,
    value: Tuple[int, int, int],
    setter: Callable[[Tuple[int, int, int]], None],
    on_change: Callable[[], None],
) -> QWidget:
    def _h(c):
        setter(c)
        on_change()
    btn = ColorButton(value, _h)
    return _row(label, btn)


# ============================================================
#   ГРУППА (collapsible group box)
# ============================================================
class Group(QGroupBox):
    """GroupBox с заголовком и опциональным пояснением сверху."""

    def __init__(self, title: str, hint: Optional[str] = None):
        super().__init__(title)
        self.setCheckable(False)
        self._v = QVBoxLayout(self)
        self._v.setContentsMargins(10, 14, 10, 10)
        self._v.setSpacing(6)
        if hint:
            lbl = QLabel(hint)
            lbl.setWordWrap(True)
            lbl.setStyleSheet("color: #777; font-size: 11px; padding-bottom: 4px;")
            self._v.addWidget(lbl)

    def add(self, w: QWidget):
        self._v.addWidget(w)

    def add_separator(self):
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("color: #ddd;")
        self._v.addWidget(line)

    def add_subtitle(self, text: str):
        lbl = QLabel(text)
        lbl.setStyleSheet("color: #555; font-weight: bold; padding-top: 4px;")
        self._v.addWidget(lbl)