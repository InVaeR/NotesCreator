"""Корневой конфиг рендера.

Все настройки разложены по тематическим группам:
- page.py   → PageConfig, MarginsConfig, LayoutConfig, BindingConfig
- decor.py  → PaperConfig, GridConfig, RedLineConfig
- text.py   → FontConfig, InkConfig
- human.py  → HumanConfig
"""
from dataclasses import dataclass, field, is_dataclass, fields
import json
from pathlib import Path
from typing import Any, Dict

from .page  import PageConfig, MarginsConfig, LayoutConfig, BindingConfig
from .decor import PaperConfig, GridConfig, RedLineConfig
from .text  import FontConfig, InkConfig, FontVariant
from .human import HumanConfig
from .hyphen import HyphenationConfig


@dataclass
class RenderConfig:
    page:     PageConfig    = field(default_factory=PageConfig)
    margins:  MarginsConfig = field(default_factory=MarginsConfig)
    layout:   LayoutConfig  = field(default_factory=LayoutConfig)
    binding:  BindingConfig = field(default_factory=BindingConfig)
    paper:    PaperConfig   = field(default_factory=PaperConfig)
    grid:     GridConfig    = field(default_factory=GridConfig)
    red_line: RedLineConfig = field(default_factory=RedLineConfig)
    font:     FontConfig    = field(default_factory=FontConfig)
    ink:      InkConfig     = field(default_factory=InkConfig)
    human:    HumanConfig   = field(default_factory=HumanConfig)
    hyphen:   HyphenationConfig = field(default_factory=HyphenationConfig)
    seed:     int           = 1

    def __post_init__(self):
        # если список шрифтов пуст — попытаемся подставить дефолтный
        if not self.font.variants:
            from pathlib import Path
            from .text import FontVariant
            default = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Caveat-VariableFont_wght.ttf"
            if default.exists():
                self.font.variants.append(
                    FontVariant(path=str(default), weight=1.0, enabled=True)
                )

    # ----------------------------------------------------------
    #   СЕРИАЛИЗАЦИЯ
    # ----------------------------------------------------------
    def to_dict(self) -> Dict[str, Any]:
        return _to_plain(self)

    def save(self, path: Path):
        path = Path(path)
        path.write_text(
            json.dumps(self.to_dict(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RenderConfig":
        cfg = cls()
        _merge_into_dataclass(cfg, data)
        return cfg

    @classmethod
    def load(cls, path: Path) -> "RenderConfig":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_dict(data)


# ============================================================
#   ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ СЕРИАЛИЗАЦИИ
# ============================================================
def _to_plain(obj: Any) -> Any:
    if is_dataclass(obj):
        return {f.name: _to_plain(getattr(obj, f.name)) for f in fields(obj)}
    if isinstance(obj, (list, tuple)):
        return [_to_plain(x) for x in obj]
    return obj

def _merge_into_dataclass(target: Any, data: Dict[str, Any]):
    if not is_dataclass(target) or not isinstance(data, dict):
        return
    known = {f.name: f for f in fields(target)}
    for key, value in data.items():
        if key not in known:
            continue
        current = getattr(target, key)

        # список вариантов шрифтов: восстановим из dict-ов
        if key == "variants" and isinstance(value, list):
            from .text import FontVariant
            restored = []
            for item in value:
                if isinstance(item, dict):
                    restored.append(FontVariant(**item))
                elif isinstance(item, FontVariant):
                    restored.append(item)
            setattr(target, key, restored)
            continue

        if is_dataclass(current) and isinstance(value, dict):
            _merge_into_dataclass(current, value)
        elif isinstance(current, tuple) and isinstance(value, list):
            setattr(target, key, tuple(value))
        elif isinstance(current, list) and isinstance(value, list):
            restored = []
            for item in value:
                if isinstance(item, list):
                    restored.append(tuple(item))
                else:
                    restored.append(item)
            setattr(target, key, restored)
        else:
            setattr(target, key, value)