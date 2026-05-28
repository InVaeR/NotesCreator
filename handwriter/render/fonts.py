"""Загрузка шрифтов и подбор размеров.

Поддерживает множественные варианты шрифта: для каждой буквы/слова/строки
случайно выбирается один из активных вариантов пропорционально весу.
"""
import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from PIL import ImageFont

from ..config import RenderConfig
from .geometry import mm_to_px


@dataclass
class LoadedVariant:
    """Один загруженный шрифт со всеми размерами."""
    path:    str
    weight:  float
    # Кеш: kind ("normal"/"h1"/"h2"/"h3") → ImageFont
    fonts:   Dict[str, ImageFont.FreeTypeFont]


class FontPool:
    """Пул загруженных вариантов шрифтов.

    Использование:
        pool.pick_variant(rng) → LoadedVariant
        pool.get_font(variant, kind) → ImageFont
    """

    def __init__(self, variants: List[LoadedVariant]):
        if not variants:
            raise RuntimeError("Не загружено ни одного шрифта.")
        self.variants = variants
        self._weights = [v.weight for v in variants]
        self._total_w = sum(self._weights)
        if self._total_w <= 0:
            # все веса 0 — превратим в равномерное
            self._weights = [1.0] * len(variants)
            self._total_w = float(len(variants))

    def widest_font(self, kind: str) -> ImageFont.FreeTypeFont:
        """Возвращает шрифт, у которого средняя ширина символа максимальна.
        Используется для безопасного расчёта переносов строк."""
        best = None
        best_w = -1.0
        sample = "абвгдеёжзийклмнопрстуфхцчшщъыьэюяАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
        for v in self.variants:
            f = v.fonts.get(kind, v.fonts["normal"])
            w = f.getlength(sample)
            if w > best_w:
                best_w = w
                best = f
        return best or self.variants[0].fonts[kind]
    
    def pick_variant(self, rng: random.Random) -> LoadedVariant:
        """Случайный вариант пропорционально весу."""
        if len(self.variants) == 1:
            return self.variants[0]
        r = rng.random() * self._total_w
        acc = 0.0
        for v, w in zip(self.variants, self._weights):
            acc += w
            if r <= acc:
                return v
        return self.variants[-1]

    def get_font(self, variant: LoadedVariant, kind: str) -> ImageFont.FreeTypeFont:
        return variant.fonts.get(kind, variant.fonts["normal"])

    # Удобный «первый» вариант — для измерений ширины при wrap'е
    @property
    def primary(self) -> LoadedVariant:
        return self.variants[0]


# ============================================================
#   ЗАГРУЗКА
# ============================================================
def load_font_pool(cfg: RenderConfig) -> FontPool:
    """Грузит все enabled-варианты из cfg.font.variants во все размеры."""
    active = [v for v in cfg.font.variants if v.enabled and v.path]
    if not active:
        raise RuntimeError(
            "Не задано ни одного шрифта. "
            "Добавь хотя бы один файл в группе «Шрифт»."
        )

    dpi = cfg.page.dpi
    sizes_mm = {
        "normal": cfg.font.size_mm,
        "h1":     cfg.font.size_h1_mm,
        "h2":     cfg.font.size_h2_mm,
        "h3":     cfg.font.size_h3_mm,
    }

    loaded: List[LoadedVariant] = []
    for v in active:
        fonts: Dict[str, ImageFont.FreeTypeFont] = {}
        for kind, mm in sizes_mm.items():
            size_px = mm_to_px(mm, dpi)
            try:
                fonts[kind] = ImageFont.truetype(v.path, size=size_px)
            except Exception as e:
                raise RuntimeError(
                    f"Не удалось загрузить шрифт {v.path}: {e}"
                )
        loaded.append(LoadedVariant(path=v.path, weight=v.weight, fonts=fonts))

    return FontPool(loaded)