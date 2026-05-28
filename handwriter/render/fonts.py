"""Загрузка шрифтов и подбор размеров.

В новой архитектуре размер шрифта задаётся в МИЛЛИМЕТРАХ.
Эта величина = высота прописной (capital height), а не межстрочье.
"""
from dataclasses import dataclass
from PIL import ImageFont

from ..config import RenderConfig
from .geometry import mm_to_px


@dataclass
class FontSet:
    """Набор подобранных шрифтов под все типы блоков."""
    normal: ImageFont.FreeTypeFont
    bold:   ImageFont.FreeTypeFont
    h1:     ImageFont.FreeTypeFont
    h2:     ImageFont.FreeTypeFont
    h3:     ImageFont.FreeTypeFont


def load_fonts(cfg: RenderConfig) -> FontSet:
    """Загружает шрифт под нужные размеры. Если путь не задан или файл
    битый — падает с ясной ошибкой."""
    if not cfg.font.path:
        raise RuntimeError("Не выбран шрифт (cfg.font.path пуст).")

    dpi = cfg.page.dpi

    def make(size_mm: float, weight: int) -> ImageFont.FreeTypeFont:
        # размер ImageFont — в пикселях
        size_px = mm_to_px(size_mm, dpi)
        try:
            return ImageFont.truetype(
                cfg.font.path, size=size_px,
                # variation_axes игнорируется, если шрифт не variable;
                # ставим weight через layout_engine при возможности
            )
        except Exception as e:
            raise RuntimeError(
                f"Не удалось загрузить шрифт {cfg.font.path}: {e}"
            )

    w = cfg.font.weight
    wb = cfg.font.weight_bold

    return FontSet(
        normal = make(cfg.font.size_mm,    w),
        bold   = make(cfg.font.size_mm,    wb),
        h1     = make(cfg.font.size_h1_mm, wb),
        h2     = make(cfg.font.size_h2_mm, wb),
        h3     = make(cfg.font.size_h3_mm, wb),
    )


def font_for_kind(fonts: FontSet, kind: str, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Возвращает подходящий шрифт под тип блока."""
    if kind == "h1": return fonts.h1
    if kind == "h2": return fonts.h2
    if kind == "h3": return fonts.h3
    return fonts.bold if bold else fonts.normal