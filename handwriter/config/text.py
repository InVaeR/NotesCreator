"""Параметры шрифта и чернил."""
from dataclasses import dataclass, field
from typing import List, Tuple


@dataclass
class FontConfig:
    """Размер задаётся в мм (высота прописной буквы).
    Подобран так, чтобы буква вписывалась в одну клетку 5 мм
    с небольшим воздухом."""
    path:         str   = ""
    weight:       int   = 500
    weight_bold:  int   = 700

    size_mm:      float = 5.0
    size_h1_mm:   float = 8.0
    size_h2_mm:   float = 6.0
    size_h3_mm:   float = 5.0


@dataclass
class InkConfig:
    """Чернила: цвет, вариации, нажим, помарки."""
    colors: List[Tuple[int, int, int]] = field(default_factory=lambda: [
        (20, 30, 90)
    ])
    variation:       int   = 25         # ± по каждому каналу RGB
    pressure_chance: float = 0.08       # шанс «толстого» штриха
    pressure_offset: float = 0.5        # сдвиг для имитации нажима (px)
    fade_chance:     float = 0.05       # шанс «бледного» штриха
    fade_alpha:      int   = 200        # альфа для бледных
    smudge_chance:   float = 0.003      # шанс кляксы
    