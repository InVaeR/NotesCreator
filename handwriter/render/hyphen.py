"""Перенос слов по слогам.

Использует pyphen (паттерны Лян-Кнута, тот же алгоритм, что в LaTeX).
Если pyphen не установлен или нужный язык недоступен — гейт безопасно
выключается, и переносы просто не применяются (слова уходят на новую
строку целиком, как было раньше).
"""
from typing import List

try:
    import pyphen
    _HAS_PYPHEN = True
except ImportError:
    _HAS_PYPHEN = False


class Hyphenator:
    """Тонкая обёртка над pyphen с одним методом split_points().

    Атрибут `available` сообщает, удалось ли инициализировать словарь.
    """

    def __init__(self, lang: str = "ru_RU",
                 min_left: int = 2, min_right: int = 2):
        self.min_left = min_left
        self.min_right = min_right
        self._dic = None
        if _HAS_PYPHEN:
            try:
                self._dic = pyphen.Pyphen(
                    lang=lang, left=min_left, right=min_right
                )
            except KeyError:
                self._dic = None  # язык не найден

    @property
    def available(self) -> bool:
        return self._dic is not None

    def split_points(self, word: str) -> List[int]:
        """Индексы возможных разрывов внутри слова.

        Индекс — это позиция первого символа ВТОРОЙ части.
        Пример: 'снеговик' → [3, 5]  (сне|го|вик)
        """
        if not self._dic or len(word) < 4:
            return []
        return list(self._dic.positions(word))