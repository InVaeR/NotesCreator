"""Фоновые слои: бумага, клетки, красная линия.

ВСЁ ЗДЕСЬ — ЧИСТАЯ ДЕКОРАЦИЯ. Ни одна функция этого модуля
не влияет на координаты текста.
"""
from PIL import Image, ImageDraw

from ..config import RenderConfig
from .geometry import PageGeometry, mm_to_px
from .effects import apply_paper_noise


def render_background(cfg: RenderConfig, geom: PageGeometry) -> Image.Image:
    """Создаёт фоновый слой страницы со всеми декоративными элементами."""
    img = Image.new("RGB", (geom.page_w, geom.page_h), cfg.paper.color)

    if cfg.paper.noise:
        apply_paper_noise(img)

    if cfg.grid.show:
        _draw_grid(img, cfg, geom)

    if cfg.red_line.show:
        _draw_red_line(img, cfg, geom)

    return img


# ============================================================
#   КЛЕТКИ
# ============================================================
def _draw_grid(img: Image.Image, cfg: RenderConfig, geom: PageGeometry):
    """Сетка клеток на всю страницу (без привязки к полям/тексту)."""
    cell = mm_to_px(cfg.grid.cell_mm, cfg.page.dpi)
    if cell <= 0:
        return

    # рисуем на отдельном RGBA-слое, чтобы корректно работала прозрачность
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    color = (*cfg.grid.color, cfg.grid.opacity)
    thick = max(1, cfg.grid.thickness)

    # вертикальные линии
    x = 0
    while x <= geom.page_w:
        d.line([(x, 0), (x, geom.page_h)], fill=color, width=thick)
        x += cell

    # горизонтальные линии
    y = 0
    while y <= geom.page_h:
        d.line([(0, y), (geom.page_w, y)], fill=color, width=thick)
        y += cell

    img.paste(overlay, (0, 0), overlay)


# ============================================================
#   КРАСНАЯ ЛИНИЯ
# ============================================================
def _draw_red_line(img: Image.Image, cfg: RenderConfig, geom: PageGeometry):
    """Вертикальная красная линия. Положение зависит от cfg.red_line.side."""
    offset = mm_to_px(cfg.red_line.offset_mm, cfg.page.dpi)
    side = cfg.red_line.side

    if side == "fixed_from_left":
        x = offset
    elif side == "edge":
        if geom.binding == "left":
            x = geom.page_w - offset
        else:
            x = offset
    else:  # "binding" (по умолчанию)
        if geom.binding == "left":
            x = offset
        else:
            x = geom.page_w - offset

    # линия за границей страницы — не рисуем
    if not (0 <= x <= geom.page_w):
        return

    d = ImageDraw.Draw(img)
    d.line(
        [(x, 0), (x, geom.page_h)],
        fill=cfg.red_line.color,
        width=max(1, cfg.red_line.thickness),
    )