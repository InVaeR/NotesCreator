"""Перенос строк: разбиение текста абзаца на строки по ширине.

Поддерживает разрыв длинных слов через дефис (если включена hyphenation).
"""
import random
from dataclasses import dataclass
from typing import List, Optional, Tuple

from PIL import ImageFont

from .hyphen import Hyphenator


@dataclass
class Token:
    """Кусок текста, который рисуется как единое целое (с одинаковыми стилями)."""
    text: str
    bold: bool = False


@dataclass
class Line:
    """Готовая к рендеру строка из токенов."""
    tokens: List[Token]
    indent_px: int = 0     # отступ слева внутри активной зоны


def measure_text(font: ImageFont.FreeTypeFont, text: str) -> int:
    """Ширина строки в пикселях."""
    if not text:
        return 0
    return int(font.getlength(text))


# ============================================================
#   ПЕРЕНОС СТРОК
# ============================================================
def wrap_tokens(
    tokens: List[Token],
    font: ImageFont.FreeTypeFont,
    max_width: int,
    first_line_indent: int = 0,
    body_indent: int = 0,
    hyphenator: Optional[Hyphenator] = None,
    hyphen_chance: float = 0.7,
    hyphen_char: str = "-",
    min_word_length: int = 5,
    rng: Optional[random.Random] = None,
) -> List[Line]:
    """Разбивает поток токенов на строки по ширине.

    Если hyphenator задан и слово не помещается — может разорвать его по слогам:
      • с вероятностью hyphen_chance ищется максимально длинный префикс
        слова+дефис, помещающийся в строку;
      • остаток уезжает на следующую строку.
    Если слово делить невыгодно/невозможно — слово целиком уезжает дальше.
    """
    if not tokens:
        return []

    rng = rng or random.Random()
    lines: List[Line] = []
    current: List[Token] = []
    current_w = 0
    indent = first_line_indent
    available = max_width - indent
    space_w = measure_text(font, " ")
    hyphen_w = measure_text(font, hyphen_char)

    def flush():
        """Закрыть текущую строку и начать новую с body_indent."""
        nonlocal current, current_w, indent, available
        lines.append(Line(tokens=current, indent_px=indent))
        current = []
        current_w = 0
        indent = body_indent
        available = max_width - indent

    def append_word(word: str, bold: bool, with_leading_space: bool):
        """Добавить слово в current. with_leading_space = ставить ли пробел перед ним."""
        nonlocal current_w
        prefix = " " if with_leading_space else ""
        text = prefix + word
        if current and current[-1].bold == bold:
            current[-1] = Token(text=current[-1].text + text, bold=bold)
        else:
            current.append(Token(text=text.lstrip(" ") if not current else text, bold=bold))
        current_w += measure_text(font, text)

    for tok in tokens:
        words = tok.text.split(" ")
        for word_idx, word in enumerate(words):
            if not word:
                # пустая строка из split — пропуск (двойной пробел и т.п.)
                continue

            w = measure_text(font, word)
            need_space = bool(current)
            need = w + (space_w if need_space else 0)

            # ----- помещается как есть -----
            if not current or current_w + need <= available:
                append_word(word, tok.bold, with_leading_space=need_space)
                continue

            # ----- НЕ помещается. Пробуем перенос -----
            split_result = _try_hyphenate(
                word, font, available - current_w - (space_w if need_space else 0),
                hyphenator, hyphen_chance, hyphen_char, min_word_length,
                hyphen_w, rng,
            )
            if split_result is not None:
                left_part, right_part = split_result
                # левая часть + дефис → в текущую строку
                append_word(left_part + hyphen_char, tok.bold,
                            with_leading_space=need_space)
                flush()
                # правая часть → на новую строку, без ведущего пробела
                append_word(right_part, tok.bold, with_leading_space=False)
                continue

            # ----- перенос не вышел: слово целиком на новую строку -----
            flush()
            append_word(word, tok.bold, with_leading_space=False)

    if current:
        lines.append(Line(tokens=current, indent_px=indent))

    return lines


# ============================================================
#   ПОПЫТКА ПЕРЕНОСА ОДНОГО СЛОВА
# ============================================================
def _try_hyphenate(
    word: str,
    font: ImageFont.FreeTypeFont,
    available_px: int,
    hyphenator: Optional[Hyphenator],
    chance: float,
    hyphen_char: str,
    min_word_length: int,
    hyphen_w: int,
    rng: random.Random,
) -> Optional[Tuple[str, str]]:
    """Пытается разорвать слово так, чтобы левая часть + дефис уместилась
    в available_px. Возвращает (left, right) или None — если не получилось
    или человек решил «не переносить».
    """
    # быстрые отказы
    if hyphenator is None or not hyphenator.available:
        return None
    if len(word) < min_word_length:
        return None
    if available_px <= hyphen_w:
        # вообще ничего не влезет, даже один дефис
        return None
    # «человеческий» отказ
    if rng.random() >= chance:
        return None

    points = hyphenator.split_points(word)
    if not points:
        return None

    # Если в слове есть «не-буквенные» хвосты (запятая, точка) — pyphen их
    # обычно не трогает, но на всякий случай отделим. Берём «ядро» слова
    # для переноса, а пунктуацию приклеим к правой части.
    core, tail = _strip_trailing_punct(word)
    if core is not word:
        # пересчёт точек для core (они и так относятся к core, если хвост был
        # отделён pyphen-ом сам). Подстрахуемся:
        points = hyphenator.split_points(core)
        if not points:
            return None
    else:
        tail = ""

    # Ищем максимально длинный префикс, который влезает с дефисом.
    best_left = None
    for cut in points:
        left = core[:cut]
        right = core[cut:]
        if not left or not right:
            continue
        candidate_w = measure_text(font, left + hyphen_char)
        if candidate_w <= available_px:
            best_left = cut    # запоминаем — пробуем следующий, более длинный
        else:
            break              # дальше будет только хуже

    if best_left is None:
        return None

    left = core[:best_left]
    right = core[best_left:] + tail
    return left, right


def _strip_trailing_punct(word: str) -> Tuple[str, str]:
    """Отделяет хвостовую пунктуацию: 'слово,' → ('слово', ',')."""
    i = len(word)
    while i > 0 and not word[i - 1].isalpha():
        i -= 1
    if i == len(word):
        return word, ""
    return word[:i], word[i:]


# ============================================================
#   ВСПОМОГАТЕЛЬНОЕ
# ============================================================
def block_to_tokens(block) -> List[Token]:
    """Конвертирует parser.Block → список Token для рендера."""
    if not block.runs:
        return []
    out: List[Token] = []
    for run in block.runs:
        if out and out[-1].bold == run.bold:
            out[-1] = Token(text=out[-1].text + run.text, bold=run.bold)
        else:
            out.append(Token(text=run.text, bold=run.bold))
    return out