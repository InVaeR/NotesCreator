"""Геометрия макета: перевод мм↔px и расчёт активной зоны письма.

ВАЖНО: модуль ничего не знает о фоне (клетки, красная линия).
Макет полностью независим от декорации.
"""
from dataclasses import dataclass

from ..config import RenderConfig


@dataclass(frozen=True)
class PageGeometry:
    """Вычисленная геометрия страницы в пикселях.

    Атрибуты:
      page_w, page_h:    размер холста
      x_left, x_right:   горизонтальные границы зоны письма
      y_top, y_bottom:   вертикальные границы зоны письма
      line_h:            межстрочный интервал по умолчанию
      binding:           "left" | "right" (для какой страницы посчитано)
    """
    page_w:   int
    page_h:   int
    x_left:   int
    x_right:  int
    y_top:    int
    y_bottom: int
    line_h:   int
    binding:  str

    @property
    def text_width(self) -> int:
        return self.x_right - self.x_left


def mm_to_px(mm: float, dpi: int) -> int:
    """Перевод мм в пиксели для заданного DPI."""
    return int(round(mm * dpi / 25.4))


def compute_geometry(cfg: RenderConfig, binding: str) -> PageGeometry:
    """Считает все ключевые координаты для текущей страницы.

    Учитываются ТОЛЬКО page и margins. Декоративные слои (grid, red_line)
    игнорируются — это принципиально.
    """
    dpi = cfg.page.dpi

    page_w = mm_to_px(cfg.page.width_mm,  dpi)
    page_h = mm_to_px(cfg.page.height_mm, dpi)

    top    = mm_to_px(cfg.margins.top_mm,     dpi)
    bottom = mm_to_px(cfg.margins.bottom_mm,  dpi)
    bind   = mm_to_px(cfg.margins.binding_mm, dpi)
    edge   = mm_to_px(cfg.margins.edge_mm,    dpi)

    if binding == "left":
        # корешок слева → большое поле слева, маленькое справа
        x_left  = bind
        x_right = page_w - edge
    else:
        x_left  = edge
        x_right = page_w - bind

    return PageGeometry(
        page_w   = page_w,
        page_h   = page_h,
        x_left   = x_left,
        x_right  = x_right,
        y_top    = top,
        y_bottom = page_h - bottom,
        line_h   = mm_to_px(cfg.layout.line_height_mm, dpi),
        binding  = binding,
    )


def line_height_for_kind(cfg: RenderConfig, kind: str) -> int:
    """Высота строки в пикселях для типа блока (normal/h1/h2/h3/bullet)."""
    dpi = cfg.page.dpi
    table = {
        "normal": cfg.layout.line_height_mm,
        "h1":     cfg.layout.line_height_h1_mm,
        "h2":     cfg.layout.line_height_h2_mm,
        "h3":     cfg.layout.line_height_h3_mm,
        "bullet": cfg.layout.line_height_bullet_mm,
    }
    return mm_to_px(table.get(kind, cfg.layout.line_height_mm), dpi)