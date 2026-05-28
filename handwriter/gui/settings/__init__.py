"""Главный SettingsPanel — собирает все группы и эмитит общий сигнал."""
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QScrollArea,
)

from ...config import RenderConfig

from .page_group       import build_page_group
from .margins_group    import build_margins_group
from .layout_group     import build_layout_group
from .binding_group    import build_binding_group
from .background_group import build_background_group
from .font_group       import build_font_group
from .ink_group        import build_ink_group
from .human_group      import build_human_group
from .seed_group       import build_seed_group


class SettingsPanel(QScrollArea):
    """Прокручиваемая панель со всеми настройками.

    Сигнал `changed` эмитится при любом изменении любого поля.
    """
    changed = pyqtSignal()

    def __init__(self, cfg: RenderConfig):
        super().__init__()
        self.cfg = cfg
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(
            self.horizontalScrollBarPolicy().ScrollBarAlwaysOff
        )

        container = QWidget()
        self.setWidget(container)

        v = QVBoxLayout(container)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(10)

        emit = self.changed.emit

        # Порядок групп — от «макета» к «декору» к «эффектам».
        # Это и есть UX-послание: сначала структура, потом украшения.
        v.addWidget(build_page_group       (cfg, emit))
        v.addWidget(build_margins_group    (cfg, emit))
        v.addWidget(build_layout_group     (cfg, emit))
        v.addWidget(build_binding_group    (cfg, emit))

        v.addWidget(build_background_group (cfg, emit))   # «декор» отделён визуально

        v.addWidget(build_font_group       (cfg, emit))
        v.addWidget(build_ink_group        (cfg, emit))
        v.addWidget(build_human_group      (cfg, emit))
        v.addWidget(build_seed_group       (cfg, emit))

        v.addStretch(1)