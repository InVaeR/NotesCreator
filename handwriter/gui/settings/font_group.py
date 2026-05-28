"""Группа: шрифты — список вариантов + размеры (в мм).

Шрифты задаются СПИСКОМ. Для каждой буквы/слова/строки рендер выбирает
случайный вариант пропорционально весу. Это создаёт эффект «живого» почерка.
"""
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel,
    QCheckBox, QDoubleSpinBox, QFileDialog, QFrame, QComboBox,
)

from ...config.text import FontVariant
from .widgets import Group, make_int, make_float


def build_font_group(cfg, on_change) -> Group:
    g = Group(
        "🖋 Шрифты",
        "Можно добавить несколько шрифтов. Рендер случайно выбирает вариант "
        "пропорционально весу — для каждой буквы, слова или строки."
    )

    # ----- список вариантов -----
    g.add_subtitle("Список шрифтов")
    list_widget = _FontListWidget(cfg, on_change)
    g.add(list_widget)

    # переключатель «единицы микса»
    g.add(_make_mix_unit_combo(cfg, on_change))

    g.add_separator()

    F = cfg.font

    g.add_subtitle("Размер букв")
    g.add(make_float("Обычный",      F.size_mm,
                     lambda v: setattr(F, "size_mm", v), on_change,
                     minimum=1, maximum=50, suffix="мм", step=0.2, decimals=1))
    g.add(make_float("Заголовок H1", F.size_h1_mm,
                     lambda v: setattr(F, "size_h1_mm", v), on_change,
                     minimum=1, maximum=80, suffix="мм", step=0.2, decimals=1))
    g.add(make_float("Заголовок H2", F.size_h2_mm,
                     lambda v: setattr(F, "size_h2_mm", v), on_change,
                     minimum=1, maximum=80, suffix="мм", step=0.2, decimals=1))
    g.add(make_float("Заголовок H3", F.size_h3_mm,
                     lambda v: setattr(F, "size_h3_mm", v), on_change,
                     minimum=1, maximum=80, suffix="мм", step=0.2, decimals=1))

    g.add_separator()
    g.add_subtitle("Имитация жирного (рисуется со смещением)")
    g.add(make_float("Смещение копии",  F.bold_offset_px,
                     lambda v: setattr(F, "bold_offset_px", v), on_change,
                     minimum=0, maximum=3, step=0.1, decimals=1, suffix="px"))

    return g


# ============================================================
#   Выпадашка «единица микса»
# ============================================================
def _make_mix_unit_combo(cfg, on_change) -> QWidget:
    """Где меняется шрифт: на каждой букве / слове / строке."""
    row = QWidget()
    h = QHBoxLayout(row)
    h.setContentsMargins(0, 0, 0, 0)

    label = QLabel("Менять шрифт на каждом:")
    combo = QComboBox()
    combo.addItem("символе",  "char")
    combo.addItem("слове",    "word")
    combo.addItem("строке",   "line")

    # установим текущее значение
    idx = combo.findData(cfg.human.font_mix_unit)
    combo.setCurrentIndex(idx if idx >= 0 else 1)

    def on_pick(i):
        cfg.human.font_mix_unit = combo.itemData(i)
        on_change()

    combo.currentIndexChanged.connect(on_pick)
    h.addWidget(label)
    h.addWidget(combo, 1)
    return row


# ============================================================
#   Виджет «список вариантов шрифта»
# ============================================================
class _FontListWidget(QWidget):
    """Компактный редактор списка FontVariant.

    Каждая строка: [✓] filename.ttf  [вес ___] [×]
    Снизу — кнопка «➕ Добавить шрифт…».
    """

    def __init__(self, cfg, on_change):
        super().__init__()
        self.cfg = cfg
        self.on_change = on_change

        self._outer = QVBoxLayout(self)
        self._outer.setContentsMargins(0, 0, 0, 0)
        self._outer.setSpacing(2)

        # контейнер со списком вариантов
        self._rows_host = QVBoxLayout()
        self._rows_host.setContentsMargins(0, 0, 0, 0)
        self._rows_host.setSpacing(2)
        self._outer.addLayout(self._rows_host)

        # кнопка добавления
        btn_add = QPushButton("➕  Добавить шрифт…")
        btn_add.clicked.connect(self._on_add)
        self._outer.addWidget(btn_add)

        self._rebuild()

    # ---------- rendering ----------
    def _clear_rows(self):
        while self._rows_host.count():
            item = self._rows_host.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

    def _rebuild(self):
        self._clear_rows()
        variants = self.cfg.font.variants
        if not variants:
            empty = QLabel("Список пуст — добавьте хотя бы один шрифт.")
            empty.setStyleSheet("color: #a44; padding: 4px;")
            self._rows_host.addWidget(empty)
            return
        for i, v in enumerate(variants):
            self._rows_host.addWidget(self._make_row(i, v))

    def _make_row(self, idx: int, v: FontVariant) -> QWidget:
        from PyQt6.QtWidgets import QSlider

        row = QFrame()
        row.setFrameShape(QFrame.Shape.StyledPanel)

        outer = QVBoxLayout(row)
        outer.setContentsMargins(6, 4, 6, 4)
        outer.setSpacing(3)

        # ---------- верх: [✓] имя [✕] ----------
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(6)

        chk = QCheckBox()
        chk.setChecked(v.enabled)
        chk.setToolTip("Включить/выключить вариант")
        chk.toggled.connect(lambda val, vv=v: self._set_enabled(vv, val))
        top.addWidget(chk)

        name = QLabel(Path(v.path).name if v.path else "(не задан)")
        name.setToolTip(v.path)
        name.setStyleSheet("font-weight: 500;")
        top.addWidget(name, 1)

        btn_del = QPushButton("✕")
        btn_del.setFixedWidth(24)
        btn_del.setFixedHeight(22)
        btn_del.setToolTip("Удалить вариант")
        btn_del.clicked.connect(lambda _, i=idx: self._on_remove(i))
        top.addWidget(btn_del)

        outer.addLayout(top)

        # ---------- низ: вес [—■——————] 1.5 ----------
        bot = QHBoxLayout()
        bot.setContentsMargins(24, 0, 4, 0)
        bot.setSpacing(8)

        lbl_w = QLabel("вес")
        lbl_w.setStyleSheet("color: #888;")
        bot.addWidget(lbl_w)

        # слайдер: 0..50 (т.к. шаг 0.1), показываем как float
        sld = QSlider(Qt.Orientation.Horizontal)
        sld.setRange(0, 50)              # 0.0 .. 5.0
        sld.setSingleStep(1)
        sld.setPageStep(5)
        sld.setValue(int(round(v.weight * 10)))
        bot.addWidget(sld, 1)

        val_lbl = QLabel(f"{v.weight:.1f}")
        val_lbl.setMinimumWidth(28)
        val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        val_lbl.setStyleSheet("color: #444;")
        bot.addWidget(val_lbl)

        def _on_slide(raw, vv=v, lbl=val_lbl):
            w = raw / 10.0
            lbl.setText(f"{w:.1f}")
            self._set_weight(vv, w)

        sld.valueChanged.connect(_on_slide)

        outer.addLayout(bot)
        return row

    # ---------- handlers ----------
    def _set_enabled(self, v: FontVariant, val: bool):
        v.enabled = val
        self.on_change()

    def _set_weight(self, v: FontVariant, val: float):
        v.weight = val
        self.on_change()

    def _on_remove(self, idx: int):
        if 0 <= idx < len(self.cfg.font.variants):
            self.cfg.font.variants.pop(idx)
            self._rebuild()
            self.on_change()

    def _on_add(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Выберите файлы шрифтов",
            "",
            "Шрифты (*.ttf *.otf);;Все файлы (*.*)",
        )
        if not paths:
            return
        for p in paths:
            self.cfg.font.variants.append(FontVariant(path=p, weight=1.0, enabled=True))
        self._rebuild()
        self.on_change()