"""Геометрия страницы: размер, поля, межстрочье, переплёт."""
from dataclasses import dataclass


@dataclass
class PageConfig:
    """Физические размеры листа."""
    width_mm:  float = 148      # A5 по умолчанию
    height_mm: float = 210
    dpi:       int   = 300


@dataclass
class MarginsConfig:
    """Поля макета — границы, в которых может находиться текст.

    binding_mm — поле со стороны корешка (там, где сшивка/переплёт).
                 На страницах с правым переплётом — справа,
                 на страницах с левым — слева.
    edge_mm    — поле со стороны свободного края (противоположное корешку).
    """
    top_mm:     float = 10.0
    bottom_mm:  float = 10.0
    binding_mm: float = 25.0
    edge_mm:    float = 15.0

@dataclass
class LayoutConfig:
    """Параметры расположения текста.

    Все значения подобраны кратно 5 мм (стандартная клетка),
    чтобы базовая линия текста естественно попадала на линии клетки
    БЕЗ привязки в коде. Меняешь клетку — пересмотри значения.
    """
    line_height_mm:         float = 10.0   # 2 клетки
    line_height_h1_mm:      float = 10.0
    line_height_h2_mm:      float = 10.0
    line_height_h3_mm:      float = 10.0
    line_height_bullet_mm:  float = 10.0

    paragraph_spacing_mm:   float = 5.0    # 1 клетка
    paragraph_indent_mm:    float = 0.0    # без красной строки
    bullet_indent_mm:       float = 5.0    # 1 клетка

@dataclass
class BindingConfig:
    """Сторона переплёта."""
    alternate:  bool = True       # чередовать стороны для разворота
    first_page: str  = "left"     # "left" | "right"