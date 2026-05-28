"""Параметры шрифта и чернил."""
from dataclasses import dataclass, field
from typing import List, Tuple


@dataclass
class FontVariant:
    """Один TTF/OTF файл в составе набора шрифтов.

    weight  — вес для случайного выбора (0..10). Больше = чаще.
    enabled — можно временно «выключить» вариант без удаления.
    """
    path:    str   = ""
    weight:  float = 1.0
    enabled: bool  = True


@dataclass
class FontConfig:
    """Шрифты задаются СПИСКОМ вариантов. При рендере для каждой
    буквы/слова/строки (см. HumanConfig.font_mix_unit) случайно
    выбирается один из enabled-вариантов пропорционально весу.

    Размер задаётся в мм (высота прописной буквы).
    """
    variants: List[FontVariant] = field(default_factory=list)

    # имитация жирного: рисуем дважды со смещением
    bold_offset_px: float = 0.6     # сдвиг копии (px)

    size_mm:    float = 4.0
    size_h1_mm: float = 8.0
    size_h2_mm: float = 6.0
    size_h3_mm: float = 5.0


@dataclass
class InkConfig:
    """Чернила: цвет, вариации, нажим, помарки."""
    colors: List[Tuple[int, int, int]] = field(default_factory=lambda: [
        (20, 30, 90)
    ])
    variation:       int   = 25
    pressure_chance: float = 0.08
    pressure_offset: float = 0.5
    fade_chance:     float = 0.05
    fade_alpha:      int   = 200
    smudge_chance:   float = 0.003