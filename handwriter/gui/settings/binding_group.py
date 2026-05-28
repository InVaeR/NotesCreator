"""Группа: сторона переплёта (для разворота)."""
from .widgets import Group, make_check, make_combo


def build_binding_group(cfg, on_change) -> Group:
    g = Group(
        "📖 Переплёт",
        "С какой стороны сшивается тетрадь. На чётных страницах сторона корешка зеркалится."
    )
    b = cfg.binding

    g.add(make_combo(
        "Первая страница",
        b.first_page,
        [("left", "Корешок слева"), ("right", "Корешок справа")],
        lambda v: setattr(b, "first_page", v),
        on_change,
    ))
    g.add(make_check(
        "Чередовать стороны на развороте",
        b.alternate,
        lambda v: setattr(b, "alternate", v),
        on_change,
    ))
    return g