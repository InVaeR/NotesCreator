"""Группа: ФОН страницы — бумага, клетки, красная линия.

ВАЖНО (UX): подпись в заголовке группы напоминает, что эти настройки
НЕ ВЛИЯЮТ на расположение букв. Это чисто декоративный слой.
"""
from .widgets import (
    Group, make_int, make_float, make_check, make_combo, make_color,
)


def build_background_group(cfg, on_change) -> Group:
    g = Group(
        "🎨 Фон страницы",
        "Декорация листа. Не влияет на положение текста — отключив всё, получишь чистый лист с тем же макетом."
    )

    # ----- БУМАГА -----
    g.add_subtitle("Бумага")
    P = cfg.paper
    g.add(make_color("Цвет",       P.color,
                     lambda v: setattr(P, "color", v), on_change))
    g.add(make_check("Шум/текстура", P.noise,
                     lambda v: setattr(P, "noise", v), on_change))

    g.add_separator()

    # ----- КЛЕТКИ -----
    g.add_subtitle("Клетки")
    G = cfg.grid
    g.add(make_check("Показывать клетки", G.show,
                     lambda v: setattr(G, "show", v), on_change))
    g.add(make_float("Размер клетки",     G.cell_mm,
                     lambda v: setattr(G, "cell_mm", v), on_change,
                     minimum=1, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_int(  "Толщина линий",     G.thickness,
                     lambda v: setattr(G, "thickness", v), on_change,
                     minimum=1, maximum=10, suffix="px"))
    g.add(make_int(  "Непрозрачность",    G.opacity,
                     lambda v: setattr(G, "opacity", v), on_change,
                     minimum=0, maximum=255))
    g.add(make_color("Цвет клеток",       G.color,
                     lambda v: setattr(G, "color", v), on_change))

    g.add_separator()

    # ----- КРАСНАЯ ЛИНИЯ -----
    g.add_subtitle("Красная линия")
    R = cfg.red_line
    g.add(make_check("Показывать линию",  R.show,
                     lambda v: setattr(R, "show", v), on_change))
    g.add(make_combo("Привязка",          R.side, [
                         ("binding",         "От корешка"),
                         ("edge",            "От свободного края"),
                         ("fixed_from_left", "От левого края (фикс.)"),
                     ],
                     lambda v: setattr(R, "side", v), on_change))
    g.add(make_float("Отступ",            R.offset_mm,
                     lambda v: setattr(R, "offset_mm", v), on_change,
                     minimum=0, maximum=200, suffix="мм", step=0.5, decimals=1))
    g.add(make_int(  "Толщина",           R.thickness,
                     lambda v: setattr(R, "thickness", v), on_change,
                     minimum=1, maximum=10, suffix="px"))
    g.add(make_color("Цвет",              R.color,
                     lambda v: setattr(R, "color", v), on_change))
    return g