"""Группа: межстрочье и отступы абзацев."""
from .widgets import Group, make_float


def build_layout_group(cfg, on_change) -> Group:
    g = Group(
        "📏 Расположение текста",
        "Межстрочный интервал и отступы абзацев. От размера клетки не зависит."
    )
    L = cfg.layout

    g.add_subtitle("Межстрочный интервал")
    g.add(make_float("Обычный текст", L.line_height_mm,
                     lambda v: setattr(L, "line_height_mm", v), on_change,
                     minimum=2, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Заголовок H1",  L.line_height_h1_mm,
                     lambda v: setattr(L, "line_height_h1_mm", v), on_change,
                     minimum=2, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Заголовок H2",  L.line_height_h2_mm,
                     lambda v: setattr(L, "line_height_h2_mm", v), on_change,
                     minimum=2, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Заголовок H3",  L.line_height_h3_mm,
                     lambda v: setattr(L, "line_height_h3_mm", v), on_change,
                     minimum=2, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Маркир. список", L.line_height_bullet_mm,
                     lambda v: setattr(L, "line_height_bullet_mm", v), on_change,
                     minimum=2, maximum=50, suffix="мм", step=0.5, decimals=1))

    g.add_separator()
    g.add_subtitle("Абзацы")
    g.add(make_float("Отступ между<br> абзацами", L.paragraph_spacing_mm,
                     lambda v: setattr(L, "paragraph_spacing_mm", v), on_change,
                     minimum=0, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Красная строка",        L.paragraph_indent_mm,
                     lambda v: setattr(L, "paragraph_indent_mm", v), on_change,
                     minimum=0, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Отступ маркера списка", L.bullet_indent_mm,
                     lambda v: setattr(L, "bullet_indent_mm", v), on_change,
                     minimum=0, maximum=50, suffix="мм", step=0.5, decimals=1))
    return g