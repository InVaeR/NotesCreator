"""Рисование отдельных букв с эффектами «человечности»."""
import math
import random
from PIL import Image, ImageDraw, ImageFont

from ..config import RenderConfig
from .effects import draw_smudge


def draw_char(
    img: Image.Image,
    char: str,
    x: float,
    y: float,
    font: ImageFont.FreeTypeFont,
    base_color: tuple,
    cfg: RenderConfig,
    rng: random.Random,
    bold: bool = False,
) -> float:
    """Рисует одну букву со всеми вариациями. Возвращает ширину, на которую
    нужно сдвинуть x для следующей буквы."""
    if char == " ":
        # пробел — варьируем ширину
        base_w = font.getlength(" ")
        jitter = 1.0 + rng.uniform(
            -cfg.human.space_width_jitter,
             cfg.human.space_width_jitter,
        )
        return base_w * jitter

    # ----- вариация цвета чернил -----
    color = _vary_ink(base_color, cfg.ink.variation, rng)
    alpha = 255
    if rng.random() < cfg.ink.fade_chance:
        alpha = cfg.ink.fade_alpha

    # ----- джиттер позиции и поворот -----
    dx = rng.uniform(-cfg.human.jitter_pos_x, cfg.human.jitter_pos_x)
    dy = rng.uniform(-cfg.human.jitter_pos_y, cfg.human.jitter_pos_y)
    dy += rng.uniform(
        -cfg.human.char_baseline_drift,
         cfg.human.char_baseline_drift,
    )
    angle = rng.uniform(-cfg.human.jitter_rot, cfg.human.jitter_rot)

    # ----- джиттер размера -----
    scale = 1.0 + rng.uniform(
        -cfg.human.char_size_jitter,
         cfg.human.char_size_jitter,
    )

    # ----- рендер буквы в отдельный буфер -----
    # Буфер высотой = ascent + descent (полная высота строки шрифта).
    # Букву рисуем с anchor="ls" — left-baseline: PIL сам поставит её так,
    # чтобы базовая линия была на заданной Y. Это гарантирует, что 'А' и 'а'
    # окажутся на одной базовой линии (с правильной разницей по высоте).
    ascent, descent = font.getmetrics()

    # ширину буфера прикинем по advance буквы + запас
    advance_w = max(1, int(font.getlength(char)))
    pad = max(advance_w, ascent + descent) // 2 + 4

    buf_w = advance_w + pad * 2
    buf_h = ascent + descent + pad * 2
    buf = Image.new("RGBA", (buf_w, buf_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(buf)

    # baseline буквы в буфере проходит на этой высоте:
    baseline_in_buf = pad + ascent

    d.text((pad, baseline_in_buf), char,
           font=font, fill=(*color, alpha), anchor="ls")

    # имитация жирного: рисуем ту же букву со смещением
    if bold:
        off = cfg.font.bold_offset_px
        d.text((pad + off, baseline_in_buf), char,
               font=font, fill=(*color, alpha), anchor="ls")
        d.text((pad, baseline_in_buf - off), char,
               font=font, fill=(*color, alpha), anchor="ls")

    # имитация нажима — отдельная случайная вариация
    if rng.random() < cfg.ink.pressure_chance:
        off = cfg.ink.pressure_offset
        d.text((pad + off, baseline_in_buf), char,
               font=font, fill=(*color, alpha), anchor="ls")

    # масштаб и поворот
    if abs(scale - 1.0) > 0.001:
        new_size = (max(1, int(buf.width * scale)),
                    max(1, int(buf.height * scale)))
        buf = buf.resize(new_size, Image.LANCZOS)
    if abs(angle) > 0.01:
        buf = buf.rotate(angle, resample=Image.BICUBIC, expand=True)

    # вставка на холст.
    # y — координата БАЗОВОЙ ЛИНИИ. В буфере baseline лежит на baseline_in_buf
    # пикселе от верха буфера. Значит верх буфера на холсте = y - baseline_in_buf.
    paste_x = int(x + dx - pad)
    paste_y = int(y + dy - baseline_in_buf)
    img.paste(buf, (paste_x, paste_y), buf)

    # случайные кляксы рядом с буквой.
    # y — координата базовой линии; кляксу ставим чуть НИЖЕ неё
    # (под буквой, в районе descent'а — как капля чернил с пера).
    if rng.random() < cfg.ink.smudge_chance:
        sx = int(x + rng.uniform(-3, 3))
        sy = int(y + descent + rng.uniform(-2, 4))
        draw_smudge(img, sx, sy, color, rng)

    # advance — естественная ширина буквы + микро-разрядка
    advance = font.getlength(char)
    advance += rng.uniform(0, cfg.human.letter_spacing_jitter)
    return advance


def _vary_ink(base: tuple, amount: int, rng: random.Random) -> tuple:
    """Случайно варьирует RGB на ±amount."""
    if amount <= 0:
        return base
    return tuple(
        max(0, min(255, c + rng.randint(-amount, amount)))
        for c in base
    )