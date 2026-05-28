"""Группа: четыре поля — границы зоны письма."""
from .widgets import Group, make_float


def build_margins_group(cfg, on_change) -> Group:
    g = Group(
        "📐 Поля (границы текста)",
        "Текст располагается внутри этих полей. Поля корешка и края меняются местами на чётных/нечётных страницах автоматически."
    )
    m = cfg.margins

    g.add(make_float("Сверху",         m.top_mm,
                     lambda v: setattr(m, "top_mm", v), on_change,
                     minimum=0, maximum=200, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Снизу",          m.bottom_mm,
                     lambda v: setattr(m, "bottom_mm", v), on_change,
                     minimum=0, maximum=200, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Со стороны корешка", m.binding_mm,
                     lambda v: setattr(m, "binding_mm", v), on_change,
                     minimum=0, maximum=200, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Со стороны края",    m.edge_mm,
                     lambda v: setattr(m, "edge_mm", v), on_change,
                     minimum=0, maximum=200, suffix="мм", step=0.5, decimals=1))
    return g