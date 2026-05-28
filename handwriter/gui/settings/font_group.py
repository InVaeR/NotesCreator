"""Группа: шрифт и размеры (в мм)."""
from .widgets import Group, make_int, make_float


def build_font_group(cfg, on_change) -> Group:
    g = Group(
        "🖋 Шрифт",
        "Размеры заданы в миллиметрах (высота прописной буквы). Не зависят от размера клетки."
    )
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
    g.add_subtitle("Толщина (для variable-шрифтов)")
    g.add(make_int("Обычный вес", F.weight,
                   lambda v: setattr(F, "weight", v), on_change,
                   minimum=100, maximum=1000, step=50))
    g.add(make_int("Жирный вес",  F.weight_bold,
                   lambda v: setattr(F, "weight_bold", v), on_change,
                   minimum=100, maximum=1000, step=50))
    return g