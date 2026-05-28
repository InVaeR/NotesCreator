"""Парсер Markdown в блоки с inline-стилями."""
import re
from dataclasses import dataclass, field
from typing import List


@dataclass
class Run:
    text: str
    bold: bool = False
    italic: bool = False
    underline: bool = False
    strike: bool = False
    code: bool = False


@dataclass
class Block:
    kind: str                 # "h1","h2","h3","normal","bullet","hr","blank"
    runs: List[Run] = field(default_factory=list)

    @property
    def plain(self) -> str:
        return "".join(r.text for r in self.runs)


# Порядок важен: сначала самые длинные/специфичные маркеры
_INLINE_PATTERNS = [
    ("strike",    re.compile(r"~~(.+?)~~")),
    ("underline", re.compile(r"__(.+?)__")),
    ("bold",      re.compile(r"\*\*(.+?)\*\*")),
    ("italic",    re.compile(r"\*(.+?)\*")),
    ("italic_",   re.compile(r"_(.+?)_")),
    ("code",      re.compile(r"`(.+?)`")),
]


def _parse_inline(text: str) -> List[Run]:
    """Превращаем строку в список Run-ов с пометками стилей."""
    # Используем токенайзер на маркерах. Самый простой надёжный путь — рекурсивно.
    runs: List[Run] = [Run(text=text)]

    for style, pattern in _INLINE_PATTERNS:
        new_runs: List[Run] = []
        attr = "italic" if style == "italic_" else style
        for run in runs:
            if any([run.bold, run.italic, run.underline, run.strike, run.code]) \
               and getattr(run, attr, False):
                new_runs.append(run)
                continue
            pos = 0
            for m in pattern.finditer(run.text):
                if m.start() > pos:
                    new_runs.append(_clone(run, text=run.text[pos:m.start()]))
                inside = _clone(run, text=m.group(1))
                setattr(inside, attr, True)
                new_runs.append(inside)
                pos = m.end()
            if pos < len(run.text):
                new_runs.append(_clone(run, text=run.text[pos:]))
        runs = new_runs

    # Убираем пустые
    return [r for r in runs if r.text]


def _clone(run: Run, text: str) -> Run:
    return Run(
        text=text,
        bold=run.bold, italic=run.italic, underline=run.underline,
        strike=run.strike, code=run.code,
    )


def parse(text: str) -> List[Block]:
    blocks: List[Block] = []
    for raw in text.splitlines():
        if not raw.strip():
            blocks.append(Block("blank")); continue
        if raw.startswith("# "):
            blocks.append(Block("h1", _parse_inline(raw[2:].strip())))
        elif raw.startswith("## "):
            blocks.append(Block("h2", _parse_inline(raw[3:].strip())))
        elif raw.startswith("### "):
            blocks.append(Block("h3", _parse_inline(raw[4:].strip())))
        elif raw.strip() in ("---", "***", "___"):
            blocks.append(Block("hr"))
        elif raw.lstrip().startswith(("- ", "* ", "+ ")):
            blocks.append(Block("bullet", _parse_inline(raw.lstrip()[2:])))
        else:
            blocks.append(Block("normal", _parse_inline(raw)))
    return blocks