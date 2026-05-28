"""Главный класс рендера. Оркестрирует все подсистемы."""
import math
import random
from typing import List, Optional
from PIL import Image

from ..config import RenderConfig
from ..markdown_parser import Block

from .geometry import compute_geometry, line_height_for_kind, mm_to_px
from .background import render_background
from .fonts import load_font_pool, FontPool, LoadedVariant
from .tokens import Token, wrap_tokens
from .glyphs import draw_char
from .hyphen import Hyphenator


class Renderer:
    def __init__(self, cfg: RenderConfig):
        self.cfg = cfg
        self.font_pool: FontPool = load_font_pool(cfg)
        self._page_index = 0

        if cfg.hyphen.enabled:
            self.hyphenator = Hyphenator(
                lang     = cfg.hyphen.lang,
                min_left = cfg.hyphen.min_left,
                min_right= cfg.hyphen.min_right,
            )
        else:
            self.hyphenator = None

    # ============================================================
    #   ПУБЛИЧНЫЙ API
    # ============================================================
    def render_blocks(self, blocks: List[Block]) -> List[Image.Image]:
        pages: List[Image.Image] = []
        cursor = _Cursor()
        for block in blocks:
            self._render_block(block, cursor, pages)
        if cursor.page is not None:
            pages.append(cursor.page)
        return pages

    def render(self, md_text: str, max_pages=None, progress=None):
        from ..markdown_parser import parse
        blocks = parse(md_text)
        pages: list = []
        cursor = _Cursor()
        total = max(1, len(blocks))
        for i, block in enumerate(blocks):
            if max_pages is not None and len(pages) >= max_pages:
                break
            self._render_block(block, cursor, pages)
            if progress is not None:
                progress(i + 1, total)
        if cursor.page is not None:
            pages.append(cursor.page)
        if max_pages is not None:
            pages = pages[:max_pages]
        return pages

    # ============================================================
    #   ВНУТРЕННЕЕ
    # ============================================================
    def _new_page(self, cursor: "_Cursor"):
        binding = self._binding_for_page(self._page_index)
        geom = compute_geometry(self.cfg, binding)
        cursor.page = render_background(self.cfg, geom)
        cursor.geom = geom
        cursor.y = geom.y_top
        cursor.rng = self._make_rng()
        self._page_index += 1

    def _finalize_page(self, cursor: "_Cursor", pages: list):
        if cursor.page is not None:
            pages.append(cursor.page)
        cursor.page = None
        cursor.geom = None

    def _binding_for_page(self, idx: int) -> str:
        if not self.cfg.binding.alternate:
            return self.cfg.binding.first_page
        first = self.cfg.binding.first_page
        if first == "left":
            return "left" if idx % 2 == 0 else "right"
        else:
            return "right" if idx % 2 == 0 else "left"

    def _make_rng(self) -> random.Random:
        if self.cfg.seed >= 0:
            return random.Random(self.cfg.seed + self._page_index * 9973)
        return random.Random()

    # ----- рендер одного блока -----
    def _render_block(self, block: Block, cursor: "_Cursor", pages: list):
        if block.kind == "blank":
            if cursor.page is None:
                self._new_page(cursor)
            cursor.y += mm_to_px(self.cfg.layout.paragraph_spacing_mm,
                                 self.cfg.page.dpi)
            return

        if block.kind == "hr":
            if cursor.page is None:
                self._new_page(cursor)
            line_h = line_height_for_kind(self.cfg, "normal")
            if cursor.y + line_h > cursor.geom.y_bottom:
                self._finalize_page(cursor, pages)
                self._new_page(cursor)
            from PIL import ImageDraw
            y = cursor.y + line_h // 2
            d = ImageDraw.Draw(cursor.page)
            d.line(
                [(cursor.geom.x_left, y), (cursor.geom.x_right, y)],
                fill=(80, 80, 80),
                width=max(1, self.cfg.page.dpi // 200),
            )
            cursor.y += line_h
            return

        kind = block.kind
        line_h = line_height_for_kind(self.cfg, kind)

        # для замера ширины при wrap'е используем самый ШИРОКИЙ из вариантов
        # (worst case) — чтобы реальный рендер другим шрифтом не выходил за поле
        primary_font = self.font_pool.widest_font(kind)

        # извлекаем токены из блока
        tokens = _block_to_tokens(block)

        # отступы внутри активной зоны
        first_indent = 0
        body_indent = 0
        if kind == "bullet":
            bullet_indent_px = mm_to_px(
                self.cfg.layout.bullet_indent_mm, self.cfg.page.dpi
            )
            marker_token = Token("•  ", bold=False)
            marker_w = int(primary_font.getlength(marker_token.text))
            tokens = [marker_token] + tokens
            first_indent = bullet_indent_px
            body_indent = bullet_indent_px + marker_w
        elif kind == "normal" and self.cfg.layout.paragraph_indent_mm > 0:
            first_indent = mm_to_px(
                self.cfg.layout.paragraph_indent_mm, self.cfg.page.dpi
            )

        if cursor.page is None:
            self._new_page(cursor)

        lines = wrap_tokens(
            tokens, primary_font,
            max_width=cursor.geom.text_width,
            first_line_indent=first_indent,
            body_indent=body_indent,
            hyphenator=self.hyphenator,
            hyphen_chance=self.cfg.hyphen.hyphen_chance,
            hyphen_char=self.cfg.hyphen.hyphen_char,
            min_word_length=self.cfg.hyphen.min_word_length,
            rng=cursor.rng,
        )

        for line in lines:
            if cursor.y + line_h > cursor.geom.y_bottom:
                self._finalize_page(cursor, pages)
                self._new_page(cursor)
            self._draw_line(cursor, line, kind, line_h)
            cursor.y += line_h

        cursor.y += mm_to_px(
            self.cfg.layout.paragraph_spacing_mm, self.cfg.page.dpi
        )

    # ----- рендер одной строки -----
    def _draw_line(self, cursor: "_Cursor", line, kind: str, line_h: int):
        """Рисует строку буква за буквой. Для каждой буквы/слова/строки
        выбирается случайный вариант шрифта."""
        geom = cursor.geom
        rng = cursor.rng
        cfg = self.cfg

        start_jitter = rng.uniform(
            -cfg.human.line_start_jitter_mm,
             cfg.human.line_start_jitter_mm,
        )
        page_progress = (cursor.y - geom.y_top) / max(1, geom.y_bottom - geom.y_top)
        start_drift = cfg.human.line_start_drift_mm * page_progress
        start_offset_px = mm_to_px(start_jitter + start_drift, cfg.page.dpi)

        x = geom.x_left + line.indent_px + start_offset_px
        baseline_y = cursor.y

        wave_a = cfg.human.line_wave_amplitude
        wave_f = cfg.human.line_wave_frequency
        base_color = rng.choice(cfg.ink.colors)

        mix_unit = cfg.human.font_mix_unit  # "char" | "word" | "line"

        # для line-режима выбираем один раз
        line_variant: Optional[LoadedVariant] = None
        if mix_unit == "line":
            line_variant = self.font_pool.pick_variant(rng)

        for tok in line.tokens:
            # для word-режима — по варианту на токен (≈слово)
            word_variant: Optional[LoadedVariant] = None
            if mix_unit == "word":
                word_variant = self.font_pool.pick_variant(rng)

            word_baseline = rng.uniform(-cfg.human.word_baseline_jitter,
                                         cfg.human.word_baseline_jitter)

            for ch in tok.text:
                # выбор варианта на букву (если char-режим)
                if mix_unit == "char":
                    variant = self.font_pool.pick_variant(rng)
                elif mix_unit == "word":
                    variant = word_variant
                else:
                    variant = line_variant

                tok_font = self.font_pool.get_font(variant, kind)

                wave_dy = wave_a * math.sin(wave_f * x)
                y = baseline_y + wave_dy + word_baseline

                advance = draw_char(
                    cursor.page, ch, x, y,
                    tok_font, base_color, cfg, rng,
                    bold=tok.bold,
                )
                x += advance


# ============================================================
class _Cursor:
    __slots__ = ("page", "geom", "y", "rng")

    def __init__(self):
        self.page = None
        self.geom = None
        self.y = 0
        self.rng = None

def _block_to_tokens(block: Block) -> List[Token]:
    if not block.runs:
        return []
    out: List[Token] = []
    for run in block.runs:
        if out and out[-1].bold == run.bold:
            out[-1] = Token(text=out[-1].text + run.text, bold=run.bold)
        else:
            out.append(Token(text=run.text, bold=run.bold))
    return out