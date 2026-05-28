"""Декоративные слои: клетки, красная линия, бумага.

ВАЖНО: эти настройки НЕ ВЛИЯЮТ на макет текста. Полностью отключив всё,
получишь чистый лист с тем же расположением букв.
"""
from dataclasses import dataclass
from typing import Tuple


@dataclass
class GridConfig:
    """Сетка клеток. Чисто декоративный фон.
    Размер клетки никак не связан с межстрочным интервалом."""
    show:      bool  = True
    cell_mm:   float = 5.0
    thickness: int   = 3            # толщина линий в пикселях
    opacity:   int   = 200          # 0..255
    color:     Tuple[int, int, int] = (170, 200, 220)


@dataclass
class RedLineConfig:
    """Красная вертикальная линия. Чисто декоративный фон.

    side:
      "binding"           — на расстоянии offset_mm от корешка (классическая тетрадь)
      "edge"              — на расстоянии offset_mm от свободного края
      "fixed_from_left"   — на расстоянии offset_mm от ЛЕВОГО края страницы
                            (не зависит от стороны переплёта)
    """
    show:      bool  = True
    side:      str   = "binding"
    offset_mm: float = 20.0
    thickness: int   = 3
    color:     Tuple[int, int, int] = (200, 100, 100)


@dataclass
class PaperConfig:
    """Физическое основание листа."""
    color: Tuple[int, int, int] = (255, 255, 255)
    noise: bool = True