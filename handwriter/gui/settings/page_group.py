"""Группа: размер страницы и DPI."""
from .widgets import Group, make_float, make_int


def build_page_group(cfg, on_change) -> Group:
    g = Group(
        "📄 Страница",
        "Физические размеры листа. На текст влияет только размер — текст рендерится в пределах полей."
    )
    p = cfg.page

    def set_w(v): p.width_mm = v
    def set_h(v): p.height_mm = v
    def set_dpi(v): p.dpi = v

    g.add(make_float("Ширина",  p.width_mm,  set_w,  on_change,
                     minimum=20, maximum=2000, suffix="мм", step=1, decimals=1))
    g.add(make_float("Высота",  p.height_mm, set_h,  on_change,
                     minimum=20, maximum=2000, suffix="мм", step=1, decimals=1))
    g.add(make_int(  "Плотность", p.dpi,     set_dpi, on_change,
                     minimum=72, maximum=1200, suffix="DPI", step=50))
    return g