"""Главный класс рендера. Оркестрирует все подсистемы.

Жизненный цикл одной страницы:
  1. Считаем геометрию (geometry.py)
  2. Рисуем фон: бумага + клетки + красная линия (background.py)
  3. Загружаем шрифты (fonts.py)
  4. Разбиваем блоки на строки (tokens.py)
  5. Рисуем строки буква за буквой (glyphs.py)
"""
import math
import random
from typing import List, Iterable
from PIL import Image

from ..config import RenderConfig
from ..markdown_parser import Block

from .geometry import compute_geometry, line_height_for_kind, mm_to_px
from .background import render_background
from .fonts import load_fonts, font_for_kind, FontSet
from .tokens import Token, wrap_tokens
from .hyphen import Hyphenator
from .glyphs import draw_char


class Renderer:
    """Главный API рендера. Использование:

        r = Renderer(cfg)
        pages = r.render_blocks(blocks)  # -> List[PIL.Image]
    """

    def __init__(self, cfg: RenderConfig):
        self.cfg = cfg
        self.fonts: FontSet = load_fonts(cfg)
        self._page_index = 0
        # Инициализируем переносчик один раз на весь рендер.
        # Если pyphen не установлен — будет .available = False, переносов не будет.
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
        """Рендерит весь документ постранично."""
        pages: List[Image.Image] = []
        cursor = _Cursor()

        for block in blocks:
            self._render_block(block, cursor, pages)

        # финализируем последнюю страницу
        if cursor.page is not None:
            pages.append(cursor.page)

        return pages
    
    def render(self, md_text: str, max_pages=None, progress=None):
        """Парсит Markdown и рендерит весь документ.

        max_pages — ограничение для предпросмотра (None = без ограничений).
        progress  — колбэк (current, total) для отображения прогресса.
        """
        from ..markdown_parser import parse
        blocks = parse(md_text)

        pages: list = []
        cursor = _Cursor()
        total = max(1, len(blocks))

        for i, block in enumerate(blocks):
            # достигли лимита превью — выходим
            if max_pages is not None and len(pages) >= max_pages:
                break

            self._render_block(block, cursor, pages)

            if progress is not None:
                progress(i + 1, total)

        # добиваем последнюю незакрытую страницу
        if cursor.page is not None:
            pages.append(cursor.page)

        if max_pages is not None:
            pages = pages[:max_pages]

        return pages
    # ============================================================
    #   ВНУТРЕННЕЕ
    # ============================================================
    def _new_page(self, cursor: "_Cursor"):
        """Начинает новую страницу: считает геометрию, рисует фон."""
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
            # детерминированно, но разные страницы — разные seed'ы
            return random.Random(self.cfg.seed + self._page_index * 9973)
        return random.Random()

    # ----- рендер одного блока -----
    def _render_block(self, block: Block, cursor: "_Cursor", pages: list):
                # ----- пустая строка: вертикальный отступ -----
        if block.kind == "blank":
            if cursor.page is None:
                self._new_page(cursor)
            cursor.y += mm_to_px(self.cfg.layout.paragraph_spacing_mm,
                                 self.cfg.page.dpi)
            return

        # ----- горизонтальная линия -----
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
        
        kind = block.kind  # 'normal' | 'h1' | 'h2' | 'h3' | 'bullet'
        bold_default = kind in ("h1", "h2", "h3")
        font = font_for_kind(self.fonts, kind, bold=bold_default)
        line_h = line_height_for_kind(self.cfg, kind)

        # извлекаем токены из блока
        tokens = _block_to_tokens(block)

        # отступы внутри активной зоны
        first_indent = 0
        body_indent = 0
        if kind == "bullet":
            bullet_indent_px = mm_to_px(
                self.cfg.layout.bullet_indent_mm, self.cfg.page.dpi
            )
            # маркер «•» — первый токен. Его ширина определит,
            # на сколько сдвинется продолжение строки при переносе.
            marker_token = Token("•  ", bold=False)
            marker_w = int(font.getlength(marker_token.text))

            tokens = [marker_token] + tokens
            first_indent = bullet_indent_px              # отступ всей строки с маркером
            body_indent = bullet_indent_px + marker_w    # перенос — под текст, не под маркер
        elif kind == "normal" and self.cfg.layout.paragraph_indent_mm > 0:
            first_indent = mm_to_px(
                self.cfg.layout.paragraph_indent_mm, self.cfg.page.dpi
            )

        # начинаем страницу при необходимости
        if cursor.page is None:
            self._new_page(cursor)

        # Для переносов нужен RNG — берём общий курсорный, чтобы при заданном
        # seed результат был детерминирован. Если страница ещё не открыта
        # (первый блок), используем временный.
        wrap_rng = cursor.rng if cursor.rng is not None else random.Random()

        lines = wrap_tokens(
            tokens, font,
            max_width=cursor.geom.text_width,
            first_line_indent=first_indent,
            body_indent=body_indent,
            hyphenator=self.hyphenator,
            hyphen_chance=self.cfg.hyphen.hyphen_chance,
            hyphen_char=self.cfg.hyphen.hyphen_char,
            min_word_length=self.cfg.hyphen.min_word_length,
            rng=cursor.rng,
        )

        # рисуем строки одну за другой, перескакивая на новую страницу при нехватке места
        for i, line in enumerate(lines):
            # проверяем, влезает ли строка
            if cursor.y + line_h > cursor.geom.y_bottom:
                self._finalize_page(cursor, pages)
                self._new_page(cursor)

            self._draw_line(cursor, line, font, line_h)
            cursor.y += line_h

        # отступ после абзаца
        cursor.y += mm_to_px(
            self.cfg.layout.paragraph_spacing_mm, self.cfg.page.dpi
        )

    # ----- рендер одной строки -----
    def _draw_line(self, cursor: "_Cursor", line, font, line_h: int):
        """Рисует строку буква за буквой с учётом всех джиттеров.

        ВАЖНО: cursor.y — это позиция БАЗОВОЙ ЛИНИИ строки в пикселях
        от верха страницы. НЕ верх строки. Это даёт детерминированное
        попадание на линии клетки при правильно подобранных параметрах
        (top_margin и line_height кратны cell_mm).
        """
        geom = cursor.geom
        rng = cursor.rng
        cfg = self.cfg

        # стартовый X = левая граница + индент строки + джиттер начала
        start_jitter = rng.uniform(
            -cfg.human.line_start_jitter_mm,
             cfg.human.line_start_jitter_mm,
        )
        # систематический «уклон» — нарастает к низу страницы
        page_progress = (cursor.y - geom.y_top) / max(1, geom.y_bottom - geom.y_top)
        start_drift = cfg.human.line_start_drift_mm * page_progress
        start_offset_px = mm_to_px(start_jitter + start_drift, cfg.page.dpi)

        x = geom.x_left + line.indent_px + start_offset_px

        # baseline_y — ЭТО И ЕСТЬ cursor.y. От шрифта не зависит.
        baseline_y = cursor.y

        # волна строки — длинная синусоида по странице
        wave_a = cfg.human.line_wave_amplitude
        wave_f = cfg.human.line_wave_frequency

        # выбираем базовый цвет чернил для всей строки
        base_color = rng.choice(cfg.ink.colors)

        # рисуем токены
        for tok in line.tokens:
            tok_font = font
            if tok.bold and font is self.fonts.normal:
                tok_font = self.fonts.bold

            # вариация на уровне слова
            word_baseline = rng.uniform(-cfg.human.word_baseline_jitter,
                                         cfg.human.word_baseline_jitter)

            for ch in tok.text:
                wave_dy = wave_a * math.sin(wave_f * x)
                y = baseline_y + wave_dy + word_baseline

                advance = draw_char(
                    cursor.page, ch, x, y,
                    tok_font, base_color, cfg, rng,
                )
                x += advance

                if x > geom.x_right:
                    return
# ============================================================
#   ВСПОМОГАТЕЛЬНЫЕ ТИПЫ
# ============================================================
class _Cursor:
    """Состояние рендера: текущая страница, позиция, ГПСЧ."""
    __slots__ = ("page", "geom", "y", "rng")

    def __init__(self):
        self.page = None
        self.geom = None
        self.y = 0
        self.rng = None


def _block_to_tokens(block: Block) -> List[Token]:
    """Конвертирует markdown_parser.Block → список Token для рендера.

    Учитываем только bold (для остальных стилей пока нет визуального
    представления — они будут добавлены позже).
    Соседние Run-ы с одинаковым bold склеиваются, чтобы wrap_tokens
    мог корректно переносить по пробелам.
    """
    if not block.runs:
        return []
    out: List[Token] = []
    for run in block.runs:
        if out and out[-1].bold == run.bold:
            out[-1] = Token(text=out[-1].text + run.text, bold=run.bold)
        else:
            out.append(Token(text=run.text, bold=run.bold))
    return out