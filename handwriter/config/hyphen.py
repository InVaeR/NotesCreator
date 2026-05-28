"""Параметры переноса слов."""
from dataclasses import dataclass


@dataclass
class HyphenationConfig:
    """Настройки переноса слов.

    enabled         — использовать переносы вообще
    lang            — код языка для словаря pyphen
    min_word_length — слова короче — никогда не делим
    min_left        — минимум букв в левой части перед дефисом
    min_right       — минимум букв в правой части после дефиса
    hyphen_chance   — вероятность ИСПОЛЬЗОВАТЬ перенос, когда есть возможность.
                      Остаток (1 - chance) → слово уезжает целиком.
    hyphen_char     — символ дефиса при переносе
    """
    enabled:         bool  = True
    lang:            str   = "ru_RU"
    min_word_length: int   = 5
    min_left:        int   = 2
    min_right:       int   = 2
    hyphen_chance:   float = 0.7
    hyphen_char:     str   = "-"