"""Перенос строк: разбиение текста абзаца на строки по ширине."""
from dataclasses import dataclass
from typing import List
from PIL import ImageFont


@dataclass
class Token:
    """Кусок текста, который рисуется как единое целое."""
    text: str
    bold: bool = False


@dataclass
class Line:
    """Готовая к рендеру строка из токенов."""
    tokens: List[Token]
    indent_px: int = 0     # отступ слева внутри активной зоны (для красной строки/маркера)


def measure_text(font: ImageFont.FreeTypeFont, text: str) -> int:
    """Ширина строки в пикселях."""
    if not text:
        return 0
    # getlength доступен в Pillow ≥ 9.2
    return int(font.getlength(text))


def wrap_tokens(
    tokens: List[Token],
    font: ImageFont.FreeTypeFont,
    max_width: int,
    first_line_indent: int = 0,
    body_indent: int = 0,
) -> List[Line]:
    """Разбивает поток токенов на строки по ширине.

    first_line_indent — отступ первой строки абзаца (красная строка).
    body_indent       — отступ остальных строк (например, под маркер списка).
    """
    if not tokens:
        return []

    lines: List[Line] = []
    current: List[Token] = []
    current_w = 0
    indent = first_line_indent
    available = max_width - indent
    space_w = measure_text(font, " ")

    for tok in tokens:
        # дробим токен на слова для корректного переноса по пробелам
        words = tok.text.split(" ")
        for i, word in enumerate(words):
            if not word:
                continue
            w = measure_text(font, word)
            need = w + (space_w if current else 0)

            if current and current_w + need > available:
                # сбрасываем строку
                lines.append(Line(tokens=current, indent_px=indent))
                current = []
                current_w = 0
                indent = body_indent
                available = max_width - indent

            if current:
                # добавляем пробел перед словом — отдельный токен не нужен,
                # вписываем в текст последнего токена
                last = current[-1]
                if last.bold == tok.bold:
                    current[-1] = Token(text=last.text + " " + word, bold=tok.bold)
                else:
                    current.append(Token(text=" " + word, bold=tok.bold))
                current_w += need
            else:
                current.append(Token(text=word, bold=tok.bold))
                current_w += w

    if current:
        lines.append(Line(tokens=current, indent_px=indent))

    return lines

def block_to_tokens(block) -> List["Token"]:
    """Конвертирует parser.Block → список Token для рендера.

    Учитываем только bold (для остальных стилей пока нет визуального
    представления — будут добавлены при необходимости).
    Соседние Run-ы с одинаковым bold склеиваются — это даёт корректный
    перенос строк по пробелам.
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