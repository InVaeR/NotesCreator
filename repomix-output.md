# Directory Structure
```
.gitignore
handwriter/__init__.py
handwriter/config/__init__.py
handwriter/config/decor.py
handwriter/config/human.py
handwriter/config/hyphen.py
handwriter/config/page.py
handwriter/config/text.py
handwriter/export.py
handwriter/gui/__init__.py
handwriter/gui/export_dialog.py
handwriter/gui/main_window.py
handwriter/gui/preview_widget.py
handwriter/gui/settings/__init__.py
handwriter/gui/settings/background_group.py
handwriter/gui/settings/binding_group.py
handwriter/gui/settings/font_group.py
handwriter/gui/settings/human_group.py
handwriter/gui/settings/ink_group.py
handwriter/gui/settings/layout_group.py
handwriter/gui/settings/margins_group.py
handwriter/gui/settings/page_group.py
handwriter/gui/settings/seed_group.py
handwriter/gui/settings/widgets.py
handwriter/markdown_parser.py
handwriter/render/__init__.py
handwriter/render/background.py
handwriter/render/effects.py
handwriter/render/fonts.py
handwriter/render/geometry.py
handwriter/render/glyphs.py
handwriter/render/hyphen.py
handwriter/render/tokens.py
main.py
readme.md
requirements.txt
```

# Files

## File: readme.md
````markdown
# NotesCreator

## 📦 Финальная архитектура

```
NotesCreator/
├─ assets/
│  └─ fonts/
│     ├─ abram-font4you.ttf
│     ├─ Brush font one.otf
│     ├─ Caveat-VariableFont_wght.ttf
│     └─ eskal_font4you.ttf
├─ examples/
│  ├─ note.md
│  └─ text.md
├─ handwriter/
│  ├─ config/               # dataclass-конфиги (шрифты, чернила, бумага, поля…)
│  │  ├─ __init__.py
│  │  ├─ decor.py
│  │  ├─ human.py
│  │  ├─ hyphen.py
│  │  ├─ page.py
│  │  └─ text.py
│  ├─ gui/
│  │  ├─ settings/                  # панель настроек, группы
│  │  │  ├─ __init__.py
│  │  │  ├─ background_group.py
│  │  │  ├─ binding_group.py
│  │  │  ├─ font_group.py
│  │  │  ├─ human_group.py
│  │  │  ├─ ink_group.py
│  │  │  ├─ layout_group.py         # wrap_tokens, геометрия
│  │  │  ├─ margins_group.py
│  │  │  ├─ page_group.py
│  │  │  ├─ seed_group.py
│  │  │  └─ widgets.py
│  │  ├─ __init__.py
│  │  ├─ export_dialog.py           # диалог экспорта
│  │  ├─ main_window.py             # окно, тулбар, превью, drag-n-drop
│  │  └─ preview_widget.py
│  ├─ render/
│  │  ├─ __init__.py                # Renderer — главный класс
│  │  ├─ background.py
│  │  ├─ effects.py
│  │  ├─ fonts.py                   # FontPool, варианты + worst-case wrap
│  │  ├─ geometry.py
│  │  ├─ glyphs.py
│  │  ├─ hyphen.py
│  │  └─ tokens.py
│  ├─ __init__.py
│  ├─ export.py                     # PNG-серии, PDF через Pillow
│  └─ markdown_parser.py
├─ output/
├─ presets/
├─ .gitignore
├─ main.py
├─ readme.md
└─ requirements.txt
```

## ✅ Что умеет

- 🖋 Несколько шрифтов с весами, смена на символ/слово/строку
- 📝 Markdown → рукопись с заголовками
- 📄 Клетчатая бумага, красная линия, поля
- 🎨 Чернила: палитра, нажим, выцветание, кляксы
- 👁 Живое превью с дебаунсом
- 💾 Пресеты (JSON), сброс к умолчанию
- 📤 Экспорт в PNG + PDF одним кликом
- 🖱 Drag-n-drop файлов (md, ttf, json)
- 💾 Запоминает геометрию окна и список шрифтов

## 💭 На случай если идеи вернутся

- **Картинки в Markdown** (`![alt](path)`) — вставка с искажениями «как наклеили»
- **Таблицы и блоки кода** — отдельные стили
- **Batch-режим** — папка с .md → папка с PDF, без GUI

## TODO

Я хочу перевести проект на PySide6 с темой qt-material.
pip install qt-material

Улучшить интерфес так как кнопки уходят за экран если окно открыто не на весь экран.

Так же сделать рефакторинг кода если в нем есть что улушчить и создать документ DOC.MD для того что бы описать весь код проекта.
````

## File: handwriter/__init__.py
````python
"""Handwriter — генератор рукописных страниц из Markdown."""
__version__ = "1.0.0"
````

## File: handwriter/config/decor.py
````python
"""Декоративные слои: клетки, красная линия, бумага.

ВАЖНО: эти настройки НЕ ВЛИЯЮТ на макет текста. Полностью отключив всё,
получишь чистый лист с тем же расположением букв.
"""
from dataclasses import dataclass
from typing import Tuple


@dataclass
class GridConfig:
    """Сетка клеток. Чисто декоративный фон.
    Размер клетки никак не связан с межстрочным интервалом."""
    show:      bool  = True
    cell_mm:   float = 5.0
    thickness: int   = 3            # толщина линий в пикселях
    opacity:   int   = 200          # 0..255
    color:     Tuple[int, int, int] = (170, 200, 220)


@dataclass
class RedLineConfig:
    """Красная вертикальная линия. Чисто декоративный фон.

    side:
      "binding"           — на расстоянии offset_mm от корешка (классическая тетрадь)
      "edge"              — на расстоянии offset_mm от свободного края
      "fixed_from_left"   — на расстоянии offset_mm от ЛЕВОГО края страницы
                            (не зависит от стороны переплёта)
    """
    show:      bool  = True
    side:      str   = "binding"
    offset_mm: float = 20.0
    thickness: int   = 3
    color:     Tuple[int, int, int] = (200, 100, 100)


@dataclass
class PaperConfig:
    """Физическое основание листа."""
    color: Tuple[int, int, int] = (255, 255, 255)
    noise: bool = True
````

## File: handwriter/config/hyphen.py
````python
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
````

## File: handwriter/export.py
````python
"""Утилиты экспорта рендеренных страниц."""
from __future__ import annotations
from pathlib import Path
from typing import List
from PIL import Image


def export_png_series(pages: List[Image.Image], out_dir: Path,
                      basename: str) -> List[Path]:
    """Сохраняет страницы как basename_001.png, basename_002.png и т.д."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: List[Path] = []
    for i, img in enumerate(pages, 1):
        p = out_dir / f"{basename}_{i:03d}.png"
        img.save(p, "PNG")
        paths.append(p)
    return paths


def export_pdf(pages: List[Image.Image], out_path: Path,
               dpi: int = 200) -> Path:
    """Сохраняет страницы в один PDF.

    Использует Pillow напрямую (без reportlab). Все страницы
    конвертируются в RGB (PDF не поддерживает альфа).
    """
    if not pages:
        raise ValueError("Нет страниц для экспорта")

    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Pillow требует RGB или L для PDF
    converted = []
    for img in pages:
        if img.mode in ("RGBA", "P"):
            bg = Image.new("RGB", img.size, "white")
            if img.mode == "RGBA":
                bg.paste(img, mask=img.split()[-1])
            else:
                bg.paste(img.convert("RGB"))
            converted.append(bg)
        elif img.mode != "RGB":
            converted.append(img.convert("RGB"))
        else:
            converted.append(img)

    first, rest = converted[0], converted[1:]
    first.save(
        out_path,
        "PDF",
        save_all=True,
        append_images=rest,
        resolution=float(dpi),
    )
    return out_path


def open_in_explorer(path: Path):
    """Открыть папку/файл в системном файловом менеджере."""
    import sys, subprocess, os
    p = str(path)
    try:
        if sys.platform.startswith("win"):
            if path.is_dir():
                os.startfile(p)  # type: ignore[attr-defined]
            else:
                subprocess.Popen(["explorer", "/select,", p])
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-R", p] if path.is_file()
                             else ["open", p])
        else:
            subprocess.Popen(["xdg-open",
                              p if path.is_dir() else str(path.parent)])
    except Exception:
        pass
````

## File: handwriter/gui/__init__.py
````python

````

## File: handwriter/gui/export_dialog.py
````python
"""Диалог расширенного рендера и экспорта."""
from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel,
    QRadioButton, QButtonGroup, QLineEdit, QPushButton, QSpinBox,
    QCheckBox, QFileDialog, QDialogButtonBox, QGroupBox, QComboBox,
)


class ExportOptions:
    """Результат диалога."""
    def __init__(self):
        self.format: str = "both"           # "png" | "pdf" | "both"
        self.out_dir: Path = Path.home()
        self.basename: str = "handwritten"
        self.pdf_dpi: int = 200
        self.open_after: bool = True
        self.max_pages: Optional[int] = None  # None = все


class ExportDialog(QDialog):
    def __init__(self, parent=None, default_dir: Optional[Path] = None,
                 default_basename: str = "handwritten"):
        super().__init__(parent)
        self.setWindowTitle("Расширенный рендер и экспорт")
        self.setModal(True)
        self.resize(540, 360)

        self.options = ExportOptions()
        if default_dir:
            self.options.out_dir = default_dir
        self.options.basename = default_basename

        self._build_ui()

    # ----------------------------------------------------------------
    def _build_ui(self):
        root = QVBoxLayout(self)

        # ----- группа: формат -----
        fmt_box = QGroupBox("Формат экспорта")
        fmt_layout = QVBoxLayout(fmt_box)
        self.rb_both = QRadioButton("PNG-страницы  +  PDF одним файлом")
        self.rb_pdf  = QRadioButton("Только PDF")
        self.rb_png  = QRadioButton("Только PNG-страницы")
        self.rb_both.setChecked(True)
        for rb in (self.rb_both, self.rb_pdf, self.rb_png):
            fmt_layout.addWidget(rb)
        root.addWidget(fmt_box)

        # ----- группа: куда сохранять -----
        path_box = QGroupBox("Куда сохранить")
        path_form = QFormLayout(path_box)

        dir_row = QHBoxLayout()
        self.dir_edit = QLineEdit(str(self.options.out_dir))
        btn_browse = QPushButton("Обзор…")
        btn_browse.clicked.connect(self._pick_dir)
        dir_row.addWidget(self.dir_edit, 1)
        dir_row.addWidget(btn_browse)
        path_form.addRow("Папка:", dir_row)

        self.name_edit = QLineEdit(self.options.basename)
        self.name_edit.setPlaceholderText("handwritten")
        path_form.addRow("Базовое имя:", self.name_edit)

        hint = QLabel("PNG будут как  basename_001.png, basename_002.png…\n"
                      "PDF будет  basename.pdf")
        hint.setStyleSheet("color: #888; font-size: 11px;")
        path_form.addRow("", hint)

        root.addWidget(path_box)

        # ----- группа: параметры -----
        opt_box = QGroupBox("Параметры")
        opt_form = QFormLayout(opt_box)

        self.dpi_spin = QSpinBox()
        self.dpi_spin.setRange(72, 600)
        self.dpi_spin.setSingleStep(50)
        self.dpi_spin.setValue(self.options.pdf_dpi)
        self.dpi_spin.setSuffix(" dpi")
        self.dpi_spin.setToolTip(
            "DPI, записываемый в PDF. На реальную плотность не влияет — "
            "страницы уже растровые. Влияет на физический размер страницы "
            "в PDF при печати."
        )
        opt_form.addRow("DPI в PDF:", self.dpi_spin)

        # ограничение по страницам
        self.limit_chk = QCheckBox("Ограничить число страниц:")
        self.limit_spin = QSpinBox()
        self.limit_spin.setRange(1, 9999)
        self.limit_spin.setValue(10)
        self.limit_spin.setEnabled(False)
        self.limit_chk.toggled.connect(self.limit_spin.setEnabled)
        lim_row = QHBoxLayout()
        lim_row.addWidget(self.limit_chk)
        lim_row.addWidget(self.limit_spin)
        lim_row.addStretch(1)
        opt_form.addRow("", lim_row)

        self.open_chk = QCheckBox("Открыть результат после сохранения")
        self.open_chk.setChecked(True)
        opt_form.addRow("", self.open_chk)

        root.addWidget(opt_box)

        root.addStretch(1)

        # ----- кнопки -----
        bb = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        bb.button(QDialogButtonBox.StandardButton.Ok).setText("🚀 Начать рендер")
        bb.button(QDialogButtonBox.StandardButton.Cancel).setText("Отмена")
        bb.accepted.connect(self._accept)
        bb.rejected.connect(self.reject)
        root.addWidget(bb)

    # ----------------------------------------------------------------
    def _pick_dir(self):
        d = QFileDialog.getExistingDirectory(
            self, "Папка для экспорта", self.dir_edit.text()
        )
        if d:
            self.dir_edit.setText(d)

    def _accept(self):
        if self.rb_pdf.isChecked():
            self.options.format = "pdf"
        elif self.rb_png.isChecked():
            self.options.format = "png"
        else:
            self.options.format = "both"

        self.options.out_dir = Path(self.dir_edit.text()).expanduser()
        self.options.basename = (self.name_edit.text().strip()
                                 or "handwritten")
        self.options.pdf_dpi = self.dpi_spin.value()
        self.options.open_after = self.open_chk.isChecked()
        self.options.max_pages = (
            self.limit_spin.value() if self.limit_chk.isChecked() else None
        )

        self.accept()

    # ----------------------------------------------------------------
    def get_options(self) -> ExportOptions:
        return self.options
````

## File: handwriter/gui/preview_widget.py
````python
"""Превью с зумом колесом мыши и панорамированием."""
from typing import List
from PIL import Image
from PyQt6.QtWidgets import (
    QGraphicsView, QGraphicsScene, QGraphicsPixmapItem
)
from PyQt6.QtGui import QPixmap, QImage, QPainter, QWheelEvent
from PyQt6.QtCore import Qt


class PreviewWidget(QGraphicsView):
    """Графическое представление с зумом (Ctrl+колесо или просто колесо)
    и панорамированием (зажатая ЛКМ или средняя кнопка)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene_ = QGraphicsScene(self)
        self.setScene(self.scene_)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(
            QGraphicsView.ViewportAnchor.AnchorUnderMouse
        )
        self.setBackgroundBrush(Qt.GlobalColor.darkGray)
        self._zoom = 1.0

    def show_pages(self, pages: List[Image.Image], spread: bool = True):
        """Отрисовка одной или нескольких страниц.
        Если spread=True и страниц больше одной — кладём их рядом."""
        self.scene_.clear()

        if not pages:
            return

        if spread and len(pages) > 1:
            gap = 30
            h = max(p.height for p in pages)
            total_w = sum(p.width for p in pages) + gap * (len(pages) - 1)
            spread_img = Image.new("RGB", (total_w, h), (60, 60, 60))
            x = 0
            for p in pages:
                spread_img.paste(p, (x, 0))
                x += p.width + gap
            self._add_image(spread_img)
        else:
            x = 0
            for p in pages:
                item = self._add_image(p, x_offset=x)
                x += p.width + 30

        # Подгоняем под окно при первом показе
        self.fit_to_window()

    def _add_image(self, img: Image.Image, x_offset: int = 0
                   ) -> QGraphicsPixmapItem:
        qt_img = self._pil_to_qimage(img)
        pixmap = QPixmap.fromImage(qt_img)
        item = self.scene_.addPixmap(pixmap)
        item.setPos(x_offset, 0)
        item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        self.scene_.setSceneRect(self.scene_.itemsBoundingRect())
        return item

    @staticmethod
    def _pil_to_qimage(img: Image.Image) -> QImage:
        if img.mode != "RGB":
            img = img.convert("RGB")
        data = img.tobytes("raw", "RGB")
        qimg = QImage(data, img.width, img.height,
                      img.width * 3, QImage.Format.Format_RGB888)
        return qimg.copy()  # копия — чтобы данные не "уехали" из-под нас

    def wheelEvent(self, event: QWheelEvent):
        delta = event.angleDelta().y()
        factor = 1.15 if delta > 0 else 1 / 1.15
        new_zoom = self._zoom * factor
        if 0.05 < new_zoom < 10:
            self._zoom = new_zoom
            self.scale(factor, factor)

    def fit_to_window(self):
        if self.scene_.itemsBoundingRect().isEmpty():
            return
        self.resetTransform()
        self._zoom = 1.0
        self.fitInView(self.scene_.itemsBoundingRect(),
                       Qt.AspectRatioMode.KeepAspectRatio)

    def reset_zoom(self):
        self.resetTransform()
        self._zoom = 1.0
````

## File: handwriter/gui/settings/__init__.py
````python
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
````

## File: handwriter/gui/settings/background_group.py
````python
"""Группа: ФОН страницы — бумага, клетки, красная линия.

ВАЖНО (UX): подпись в заголовке группы напоминает, что эти настройки
НЕ ВЛИЯЮТ на расположение букв. Это чисто декоративный слой.
"""
from .widgets import (
    Group, make_int, make_float, make_check, make_combo, make_color,
)


def build_background_group(cfg, on_change) -> Group:
    g = Group(
        "🎨 Фон страницы",
        "Декорация листа. Не влияет на положение текста — отключив всё, получишь чистый лист с тем же макетом."
    )

    # ----- БУМАГА -----
    g.add_subtitle("Бумага")
    P = cfg.paper
    g.add(make_color("Цвет",       P.color,
                     lambda v: setattr(P, "color", v), on_change))
    g.add(make_check("Шум/текстура", P.noise,
                     lambda v: setattr(P, "noise", v), on_change))

    g.add_separator()

    # ----- КЛЕТКИ -----
    g.add_subtitle("Клетки")
    G = cfg.grid
    g.add(make_check("Показывать клетки", G.show,
                     lambda v: setattr(G, "show", v), on_change))
    g.add(make_float("Размер клетки",     G.cell_mm,
                     lambda v: setattr(G, "cell_mm", v), on_change,
                     minimum=1, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_int(  "Толщина линий",     G.thickness,
                     lambda v: setattr(G, "thickness", v), on_change,
                     minimum=1, maximum=10, suffix="px"))
    g.add(make_int(  "Непрозрачность",    G.opacity,
                     lambda v: setattr(G, "opacity", v), on_change,
                     minimum=0, maximum=255))
    g.add(make_color("Цвет клеток",       G.color,
                     lambda v: setattr(G, "color", v), on_change))

    g.add_separator()

    # ----- КРАСНАЯ ЛИНИЯ -----
    g.add_subtitle("Красная линия")
    R = cfg.red_line
    g.add(make_check("Показывать линию",  R.show,
                     lambda v: setattr(R, "show", v), on_change))
    g.add(make_combo("Привязка",          R.side, [
                         ("binding",         "От корешка"),
                         ("edge",            "От свободного края"),
                         ("fixed_from_left", "От левого края (фикс.)"),
                     ],
                     lambda v: setattr(R, "side", v), on_change))
    g.add(make_float("Отступ",            R.offset_mm,
                     lambda v: setattr(R, "offset_mm", v), on_change,
                     minimum=0, maximum=200, suffix="мм", step=0.5, decimals=1))
    g.add(make_int(  "Толщина",           R.thickness,
                     lambda v: setattr(R, "thickness", v), on_change,
                     minimum=1, maximum=10, suffix="px"))
    g.add(make_color("Цвет",              R.color,
                     lambda v: setattr(R, "color", v), on_change))
    return g
````

## File: handwriter/gui/settings/binding_group.py
````python
"""Группа: сторона переплёта (для разворота)."""
from .widgets import Group, make_check, make_combo


def build_binding_group(cfg, on_change) -> Group:
    g = Group(
        "📖 Переплёт",
        "С какой стороны сшивается тетрадь. На чётных страницах сторона корешка зеркалится."
    )
    b = cfg.binding

    g.add(make_combo(
        "Первая страница",
        b.first_page,
        [("left", "Корешок слева"), ("right", "Корешок справа")],
        lambda v: setattr(b, "first_page", v),
        on_change,
    ))
    g.add(make_check(
        "Чередовать стороны на развороте",
        b.alternate,
        lambda v: setattr(b, "alternate", v),
        on_change,
    ))
    return g
````

## File: handwriter/gui/settings/ink_group.py
````python
"""Группа: чернила — цвет, вариация, нажим, выцветание, кляксы."""
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel

from .widgets import (
    Group, make_int, make_float, ColorButton,
)


def build_ink_group(cfg, on_change) -> Group:
    g = Group(
        "🖊 Чернила",
        "Цвет ручки и его естественные вариации, нажим, выцветание, случайные кляксы."
    )
    I = cfg.ink

    # ----- список цветов -----
    g.add_subtitle("Палитра чернил (выбирается случайно для каждой строки)")
    palette = _PaletteWidget(I, on_change)
    g.add(palette)

    g.add_separator()
    g.add_subtitle("Вариации")
    g.add(make_int(  "Разброс RGB",       I.variation,
                     lambda v: setattr(I, "variation", v), on_change,
                     minimum=0, maximum=80))
    g.add(make_float("Шанс нажима",       I.pressure_chance,
                     lambda v: setattr(I, "pressure_chance", v), on_change,
                     minimum=0, maximum=1, step=0.01, decimals=2))
    g.add(make_float("Смещение нажима",   I.pressure_offset,
                     lambda v: setattr(I, "pressure_offset", v), on_change,
                     minimum=0, maximum=5, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Шанс выцветания",   I.fade_chance,
                     lambda v: setattr(I, "fade_chance", v), on_change,
                     minimum=0, maximum=1, step=0.01, decimals=2))
    g.add(make_int(  "Альфа выцветания",  I.fade_alpha,
                     lambda v: setattr(I, "fade_alpha", v), on_change,
                     minimum=0, maximum=255))
    g.add(make_float("Шанс кляксы",       I.smudge_chance,
                     lambda v: setattr(I, "smudge_chance", v), on_change,
                     minimum=0, maximum=0.1, step=0.001, decimals=4))
    return g


class _PaletteWidget(QWidget):
    """Виджет управления списком цветов чернил."""

    def __init__(self, ink_cfg, on_change):
        super().__init__()
        self.ink = ink_cfg
        self.on_change = on_change
        self._h = QHBoxLayout(self)
        self._h.setContentsMargins(0, 0, 0, 0)
        self._h.setSpacing(4)
        self._rebuild()

    def _rebuild(self):
        # чистим
        while self._h.count():
            item = self._h.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        for i, color in enumerate(self.ink.colors):
            btn = ColorButton(color, lambda c, idx=i: self._set(idx, c))
            self._h.addWidget(btn)

        add = QPushButton("+")
        add.setFixedSize(28, 22)
        add.clicked.connect(self._add)
        self._h.addWidget(add)

        rm = QPushButton("−")
        rm.setFixedSize(28, 22)
        rm.clicked.connect(self._remove)
        rm.setEnabled(len(self.ink.colors) > 1)
        self._h.addWidget(rm)

        self._h.addStretch(1)

    def _set(self, idx, color):
        self.ink.colors[idx] = color
        self.on_change()

    def _add(self):
        # дублируем последний, чтобы было что редактировать
        self.ink.colors.append(self.ink.colors[-1])
        self._rebuild()
        self.on_change()

    def _remove(self):
        if len(self.ink.colors) > 1:
            self.ink.colors.pop()
            self._rebuild()
            self.on_change()
````

## File: handwriter/gui/settings/layout_group.py
````python
"""Группа: межстрочье и отступы абзацев."""
from .widgets import Group, make_float


def build_layout_group(cfg, on_change) -> Group:
    g = Group(
        "📏 Расположение текста",
        "Межстрочный интервал и отступы абзацев. От размера клетки не зависит."
    )
    L = cfg.layout

    g.add_subtitle("Межстрочный интервал")
    g.add(make_float("Обычный текст", L.line_height_mm,
                     lambda v: setattr(L, "line_height_mm", v), on_change,
                     minimum=2, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Заголовок H1",  L.line_height_h1_mm,
                     lambda v: setattr(L, "line_height_h1_mm", v), on_change,
                     minimum=2, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Заголовок H2",  L.line_height_h2_mm,
                     lambda v: setattr(L, "line_height_h2_mm", v), on_change,
                     minimum=2, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Заголовок H3",  L.line_height_h3_mm,
                     lambda v: setattr(L, "line_height_h3_mm", v), on_change,
                     minimum=2, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Маркир. список", L.line_height_bullet_mm,
                     lambda v: setattr(L, "line_height_bullet_mm", v), on_change,
                     minimum=2, maximum=50, suffix="мм", step=0.5, decimals=1))

    g.add_separator()
    g.add_subtitle("Абзацы")
    g.add(make_float("Отступ между абзацами", L.paragraph_spacing_mm,
                     lambda v: setattr(L, "paragraph_spacing_mm", v), on_change,
                     minimum=0, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Красная строка",        L.paragraph_indent_mm,
                     lambda v: setattr(L, "paragraph_indent_mm", v), on_change,
                     minimum=0, maximum=50, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Отступ маркера списка", L.bullet_indent_mm,
                     lambda v: setattr(L, "bullet_indent_mm", v), on_change,
                     minimum=0, maximum=50, suffix="мм", step=0.5, decimals=1))
    return g
````

## File: handwriter/gui/settings/margins_group.py
````python
"""Группа: четыре поля — границы зоны письма."""
from .widgets import Group, make_float


def build_margins_group(cfg, on_change) -> Group:
    g = Group(
        "📐 Поля (границы текста)",
        "Текст располагается внутри этих полей. Поля корешка и края меняются местами на чётных/нечётных страницах автоматически."
    )
    m = cfg.margins

    g.add(make_float("Сверху",         m.top_mm,
                     lambda v: setattr(m, "top_mm", v), on_change,
                     minimum=0, maximum=200, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Снизу",          m.bottom_mm,
                     lambda v: setattr(m, "bottom_mm", v), on_change,
                     minimum=0, maximum=200, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Со стороны корешка", m.binding_mm,
                     lambda v: setattr(m, "binding_mm", v), on_change,
                     minimum=0, maximum=200, suffix="мм", step=0.5, decimals=1))
    g.add(make_float("Со стороны края",    m.edge_mm,
                     lambda v: setattr(m, "edge_mm", v), on_change,
                     minimum=0, maximum=200, suffix="мм", step=0.5, decimals=1))
    return g
````

## File: handwriter/gui/settings/page_group.py
````python
"""Группа: размер страницы и DPI."""
from .widgets import Group, make_float, make_int


def build_page_group(cfg, on_change) -> Group:
    g = Group(
        "📄 Страница",
        "Физические размеры листа. На текст влияет только размер — текст рендерится в пределах полей."
    )
    p = cfg.page

    def set_w(v): p.width_mm = v
    def set_h(v): p.height_mm = v
    def set_dpi(v): p.dpi = v

    g.add(make_float("Ширина",  p.width_mm,  set_w,  on_change,
                     minimum=20, maximum=2000, suffix="мм", step=1, decimals=1))
    g.add(make_float("Высота",  p.height_mm, set_h,  on_change,
                     minimum=20, maximum=2000, suffix="мм", step=1, decimals=1))
    g.add(make_int(  "Плотность", p.dpi,     set_dpi, on_change,
                     minimum=72, maximum=1200, suffix="DPI", step=50))
    return g
````

## File: handwriter/gui/settings/seed_group.py
````python
"""Группа: seed генератора случайностей."""
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QSpinBox
import random

from .widgets import Group


def build_seed_group(cfg, on_change) -> Group:
    g = Group(
        "🎲 Случайность",
        "Seed = -1 даёт каждый раз новый результат. Любое другое число — повторяемый."
    )

    row = QWidget()
    h = QHBoxLayout(row)
    h.setContentsMargins(0, 0, 0, 0)

    lbl = QLabel("Seed")
    lbl.setMinimumWidth(150)
    h.addWidget(lbl)

    sb = QSpinBox()
    sb.setRange(-1, 2_000_000_000)
    sb.setValue(int(cfg.seed))
    def _h(v):
        cfg.seed = int(v)
        on_change()
    sb.valueChanged.connect(_h)
    h.addWidget(sb, 1)

    btn = QPushButton("🎲")
    btn.setFixedWidth(34)
    btn.setToolTip("Случайный seed")
    def _rand():
        sb.setValue(random.randint(0, 2_000_000_000))
    btn.clicked.connect(_rand)
    h.addWidget(btn)

    g.add(row)
    return g
````

## File: handwriter/gui/settings/widgets.py
````python
"""Общие виджеты и фабрики полей для панели настроек.

Каждая фабрика _make_* возвращает виджет, который сам синхронизирован
с конфигом: при изменении пользователем сразу пишет значение обратно
через переданный `setter` и эмитит общий сигнал `on_change`.
"""
from typing import Callable, Optional, Sequence, Tuple

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QSpinBox, QDoubleSpinBox, QCheckBox, QComboBox, QPushButton,
    QColorDialog, QWidget, QHBoxLayout, QLabel, QVBoxLayout, QGroupBox,
    QFrame,
)


# ============================================================
#   ЦВЕТ
# ============================================================
class ColorButton(QPushButton):
    """Кнопка-квадратик с цветом. По клику открывает диалог выбора."""

    def __init__(self, color: Tuple[int, int, int],
                 on_change: Callable[[Tuple[int, int, int]], None]):
        super().__init__()
        self.setFixedSize(32, 22)
        self._on_change = on_change
        self.set_color(color)
        self.clicked.connect(self._pick)

    def set_color(self, color: Tuple[int, int, int]):
        self._color = color
        self.setStyleSheet(
            f"QPushButton {{ background-color: rgb{color}; "
            f"border: 1px solid #888; }}"
        )

    def _pick(self):
        # parent=None — диалог никак не наследует стили кнопки
        c = QColorDialog.getColor(QColor(*self._color), None, "Выбор цвета")
        if c.isValid():
            new_color = (c.red(), c.green(), c.blue())
            self.set_color(new_color)
            self._on_change(new_color)

# ============================================================
#   ФАБРИКИ ПОЛЕЙ
# ============================================================
def _row(label: str, widget: QWidget) -> QWidget:
    """Стандартная строка «лейбл — поле»."""
    box = QWidget()
    h = QHBoxLayout(box)
    h.setContentsMargins(0, 0, 0, 0)
    lbl = QLabel(label)
    lbl.setMinimumWidth(150)
    h.addWidget(lbl)
    h.addWidget(widget, 1)
    return box


def make_int(
    label: str,
    value: int,
    setter: Callable[[int], None],
    on_change: Callable[[], None],
    minimum: int = 0,
    maximum: int = 10000,
    suffix: str = "",
    step: int = 1,
) -> QWidget:
    sb = QSpinBox()
    sb.setRange(minimum, maximum)
    sb.setSingleStep(step)
    sb.setValue(int(value))
    if suffix:
        sb.setSuffix(f" {suffix}")
    def _h(v):
        setter(int(v))
        on_change()
    sb.valueChanged.connect(_h)
    return _row(label, sb)


def make_float(
    label: str,
    value: float,
    setter: Callable[[float], None],
    on_change: Callable[[], None],
    minimum: float = 0.0,
    maximum: float = 10000.0,
    suffix: str = "",
    step: float = 0.1,
    decimals: int = 2,
) -> QWidget:
    sb = QDoubleSpinBox()
    sb.setRange(minimum, maximum)
    sb.setSingleStep(step)
    sb.setDecimals(decimals)
    sb.setValue(float(value))
    if suffix:
        sb.setSuffix(f" {suffix}")
    def _h(v):
        setter(float(v))
        on_change()
    sb.valueChanged.connect(_h)
    return _row(label, sb)


def make_check(
    label: str,
    value: bool,
    setter: Callable[[bool], None],
    on_change: Callable[[], None],
) -> QWidget:
    cb = QCheckBox(label)
    cb.setChecked(bool(value))
    def _h(v):
        setter(bool(v))
        on_change()
    cb.toggled.connect(_h)
    return cb


def make_combo(
    label: str,
    value: str,
    options: Sequence[Tuple[str, str]],   # [(value, display_label)]
    setter: Callable[[str], None],
    on_change: Callable[[], None],
) -> QWidget:
    cb = QComboBox()
    for v, lbl in options:
        cb.addItem(lbl, userData=v)
    # выставляем текущее
    for i in range(cb.count()):
        if cb.itemData(i) == value:
            cb.setCurrentIndex(i)
            break
    def _h(_idx):
        setter(cb.currentData())
        on_change()
    cb.currentIndexChanged.connect(_h)
    return _row(label, cb)


def make_color(
    label: str,
    value: Tuple[int, int, int],
    setter: Callable[[Tuple[int, int, int]], None],
    on_change: Callable[[], None],
) -> QWidget:
    def _h(c):
        setter(c)
        on_change()
    btn = ColorButton(value, _h)
    return _row(label, btn)


# ============================================================
#   ГРУППА (collapsible group box)
# ============================================================
class Group(QGroupBox):
    """GroupBox с заголовком и опциональным пояснением сверху."""

    def __init__(self, title: str, hint: Optional[str] = None):
        super().__init__(title)
        self.setCheckable(False)
        self._v = QVBoxLayout(self)
        self._v.setContentsMargins(10, 14, 10, 10)
        self._v.setSpacing(6)
        if hint:
            lbl = QLabel(hint)
            lbl.setWordWrap(True)
            lbl.setStyleSheet("color: #777; font-size: 11px; padding-bottom: 4px;")
            self._v.addWidget(lbl)

    def add(self, w: QWidget):
        self._v.addWidget(w)

    def add_separator(self):
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("color: #ddd;")
        self._v.addWidget(line)

    def add_subtitle(self, text: str):
        lbl = QLabel(text)
        lbl.setStyleSheet("color: #555; font-weight: bold; padding-top: 4px;")
        self._v.addWidget(lbl)
````

## File: handwriter/markdown_parser.py
````python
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
````

## File: handwriter/render/background.py
````python
"""Фоновые слои: бумага, клетки, красная линия.

ВСЁ ЗДЕСЬ — ЧИСТАЯ ДЕКОРАЦИЯ. Ни одна функция этого модуля
не влияет на координаты текста.
"""
from PIL import Image, ImageDraw

from ..config import RenderConfig
from .geometry import PageGeometry, mm_to_px
from .effects import apply_paper_noise


def render_background(cfg: RenderConfig, geom: PageGeometry) -> Image.Image:
    """Создаёт фоновый слой страницы со всеми декоративными элементами."""
    img = Image.new("RGB", (geom.page_w, geom.page_h), cfg.paper.color)

    if cfg.paper.noise:
        apply_paper_noise(img)

    if cfg.grid.show:
        _draw_grid(img, cfg, geom)

    if cfg.red_line.show:
        _draw_red_line(img, cfg, geom)

    return img


# ============================================================
#   КЛЕТКИ
# ============================================================
def _draw_grid(img: Image.Image, cfg: RenderConfig, geom: PageGeometry):
    """Сетка клеток на всю страницу (без привязки к полям/тексту)."""
    cell = mm_to_px(cfg.grid.cell_mm, cfg.page.dpi)
    if cell <= 0:
        return

    # рисуем на отдельном RGBA-слое, чтобы корректно работала прозрачность
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    color = (*cfg.grid.color, cfg.grid.opacity)
    thick = max(1, cfg.grid.thickness)

    # вертикальные линии
    x = 0
    while x <= geom.page_w:
        d.line([(x, 0), (x, geom.page_h)], fill=color, width=thick)
        x += cell

    # горизонтальные линии
    y = 0
    while y <= geom.page_h:
        d.line([(0, y), (geom.page_w, y)], fill=color, width=thick)
        y += cell

    img.paste(overlay, (0, 0), overlay)


# ============================================================
#   КРАСНАЯ ЛИНИЯ
# ============================================================
def _draw_red_line(img: Image.Image, cfg: RenderConfig, geom: PageGeometry):
    """Вертикальная красная линия. Положение зависит от cfg.red_line.side."""
    offset = mm_to_px(cfg.red_line.offset_mm, cfg.page.dpi)
    side = cfg.red_line.side

    if side == "fixed_from_left":
        x = offset
    elif side == "edge":
        if geom.binding == "left":
            x = geom.page_w - offset
        else:
            x = offset
    else:  # "binding" (по умолчанию)
        if geom.binding == "left":
            x = offset
        else:
            x = geom.page_w - offset

    # линия за границей страницы — не рисуем
    if not (0 <= x <= geom.page_w):
        return

    d = ImageDraw.Draw(img)
    d.line(
        [(x, 0), (x, geom.page_h)],
        fill=cfg.red_line.color,
        width=max(1, cfg.red_line.thickness),
    )
````

## File: handwriter/render/effects.py
````python
"""Графические эффекты: шум бумаги, кляксы, выцветание букв."""
import random
from PIL import Image, ImageDraw, ImageFilter


def apply_paper_noise(img: Image.Image, intensity: int = 8):
    """Добавляет лёгкий шум на бумагу для эффекта неровного тона."""
    w, h = img.size
    px = img.load()
    rng = random.Random()  # системный сид — шум не должен повторяться
    for _ in range(w * h // 80):
        x = rng.randint(0, w - 1)
        y = rng.randint(0, h - 1)
        r, g, b = px[x, y]
        d = rng.randint(-intensity, intensity)
        px[x, y] = (
            max(0, min(255, r + d)),
            max(0, min(255, g + d)),
            max(0, min(255, b + d)),
        )


def draw_smudge(img: Image.Image, x: int, y: int, color, rng: random.Random):
    """Маленькая клякса возле точки (x, y)."""
    size = rng.randint(2, 5)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.ellipse(
        [x - size, y - size, x + size, y + size],
        fill=(*color, rng.randint(60, 140)),
    )
    overlay = overlay.filter(ImageFilter.GaussianBlur(1.2))
    img.paste(overlay, (0, 0), overlay)
````

## File: handwriter/render/geometry.py
````python
"""Геометрия макета: перевод мм↔px и расчёт активной зоны письма.

ВАЖНО: модуль ничего не знает о фоне (клетки, красная линия).
Макет полностью независим от декорации.
"""
from dataclasses import dataclass

from ..config import RenderConfig


@dataclass(frozen=True)
class PageGeometry:
    """Вычисленная геометрия страницы в пикселях.

    Атрибуты:
      page_w, page_h:    размер холста
      x_left, x_right:   горизонтальные границы зоны письма
      y_top, y_bottom:   вертикальные границы зоны письма
      line_h:            межстрочный интервал по умолчанию
      binding:           "left" | "right" (для какой страницы посчитано)
    """
    page_w:   int
    page_h:   int
    x_left:   int
    x_right:  int
    y_top:    int
    y_bottom: int
    line_h:   int
    binding:  str

    @property
    def text_width(self) -> int:
        return self.x_right - self.x_left


def mm_to_px(mm: float, dpi: int) -> int:
    """Перевод мм в пиксели для заданного DPI."""
    return int(round(mm * dpi / 25.4))


def compute_geometry(cfg: RenderConfig, binding: str) -> PageGeometry:
    """Считает все ключевые координаты для текущей страницы.

    Учитываются ТОЛЬКО page и margins. Декоративные слои (grid, red_line)
    игнорируются — это принципиально.
    """
    dpi = cfg.page.dpi

    page_w = mm_to_px(cfg.page.width_mm,  dpi)
    page_h = mm_to_px(cfg.page.height_mm, dpi)

    top    = mm_to_px(cfg.margins.top_mm,     dpi)
    bottom = mm_to_px(cfg.margins.bottom_mm,  dpi)
    bind   = mm_to_px(cfg.margins.binding_mm, dpi)
    edge   = mm_to_px(cfg.margins.edge_mm,    dpi)

    if binding == "left":
        # корешок слева → большое поле слева, маленькое справа
        x_left  = bind
        x_right = page_w - edge
    else:
        x_left  = edge
        x_right = page_w - bind

    return PageGeometry(
        page_w   = page_w,
        page_h   = page_h,
        x_left   = x_left,
        x_right  = x_right,
        y_top    = top,
        y_bottom = page_h - bottom,
        line_h   = mm_to_px(cfg.layout.line_height_mm, dpi),
        binding  = binding,
    )


def line_height_for_kind(cfg: RenderConfig, kind: str) -> int:
    """Высота строки в пикселях для типа блока (normal/h1/h2/h3/bullet)."""
    dpi = cfg.page.dpi
    table = {
        "normal": cfg.layout.line_height_mm,
        "h1":     cfg.layout.line_height_h1_mm,
        "h2":     cfg.layout.line_height_h2_mm,
        "h3":     cfg.layout.line_height_h3_mm,
        "bullet": cfg.layout.line_height_bullet_mm,
    }
    return mm_to_px(table.get(kind, cfg.layout.line_height_mm), dpi)
````

## File: handwriter/render/hyphen.py
````python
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
````

## File: main.py
````python
"""Точка входа в приложение."""
import sys
from PyQt6.QtWidgets import QApplication
from handwriter.gui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Handwriter")
    app.setOrganizationName("Handwriter")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
````

## File: handwriter/config/page.py
````python
"""Геометрия страницы: размер, поля, межстрочье, переплёт."""
from dataclasses import dataclass


@dataclass
class PageConfig:
    """Физические размеры листа."""
    width_mm:  float = 148      # A5 по умолчанию
    height_mm: float = 210
    dpi:       int   = 300


@dataclass
class MarginsConfig:
    """Поля макета — границы, в которых может находиться текст.

    binding_mm — поле со стороны корешка (там, где сшивка/переплёт).
                 На страницах с правым переплётом — справа,
                 на страницах с левым — слева.
    edge_mm    — поле со стороны свободного края (противоположное корешку).
    """
    top_mm:     float = 10.0
    bottom_mm:  float = 10.0
    binding_mm: float = 25.0
    edge_mm:    float = 11.0

@dataclass
class LayoutConfig:
    """Параметры расположения текста.

    Все значения подобраны кратно 5 мм (стандартная клетка),
    чтобы базовая линия текста естественно попадала на линии клетки
    БЕЗ привязки в коде. Меняешь клетку — пересмотри значения.
    """
    line_height_mm:         float = 10.0   # 2 клетки
    line_height_h1_mm:      float = 10.0
    line_height_h2_mm:      float = 10.0
    line_height_h3_mm:      float = 10.0
    line_height_bullet_mm:  float = 10.0

    paragraph_spacing_mm:   float = 0.0    # 1 клетка
    paragraph_indent_mm:    float = 0.0    # без красной строки
    bullet_indent_mm:       float = 4.0

@dataclass
class BindingConfig:
    """Сторона переплёта."""
    alternate:  bool = True       # чередовать стороны для разворота
    first_page: str  = "left"     # "left" | "right"
````

## File: handwriter/render/fonts.py
````python
"""Загрузка шрифтов и подбор размеров.

Поддерживает множественные варианты шрифта: для каждой буквы/слова/строки
случайно выбирается один из активных вариантов пропорционально весу.
"""
import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from PIL import ImageFont

from ..config import RenderConfig
from .geometry import mm_to_px


@dataclass
class LoadedVariant:
    """Один загруженный шрифт со всеми размерами."""
    path:    str
    weight:  float
    # Кеш: kind ("normal"/"h1"/"h2"/"h3") → ImageFont
    fonts:   Dict[str, ImageFont.FreeTypeFont]


class FontPool:
    """Пул загруженных вариантов шрифтов.

    Использование:
        pool.pick_variant(rng) → LoadedVariant
        pool.get_font(variant, kind) → ImageFont
    """

    def __init__(self, variants: List[LoadedVariant]):
        if not variants:
            raise RuntimeError("Не загружено ни одного шрифта.")
        self.variants = variants
        self._weights = [v.weight for v in variants]
        self._total_w = sum(self._weights)
        if self._total_w <= 0:
            # все веса 0 — превратим в равномерное
            self._weights = [1.0] * len(variants)
            self._total_w = float(len(variants))

    def widest_font(self, kind: str) -> ImageFont.FreeTypeFont:
        """Возвращает шрифт, у которого средняя ширина символа максимальна.
        Используется для безопасного расчёта переносов строк."""
        best = None
        best_w = -1.0
        sample = "абвгдеёжзийклмнопрстуфхцчшщъыьэюяАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
        for v in self.variants:
            f = v.fonts.get(kind, v.fonts["normal"])
            w = f.getlength(sample)
            if w > best_w:
                best_w = w
                best = f
        return best or self.variants[0].fonts[kind]
    
    def pick_variant(self, rng: random.Random) -> LoadedVariant:
        """Случайный вариант пропорционально весу."""
        if len(self.variants) == 1:
            return self.variants[0]
        r = rng.random() * self._total_w
        acc = 0.0
        for v, w in zip(self.variants, self._weights):
            acc += w
            if r <= acc:
                return v
        return self.variants[-1]

    def get_font(self, variant: LoadedVariant, kind: str) -> ImageFont.FreeTypeFont:
        return variant.fonts.get(kind, variant.fonts["normal"])

    # Удобный «первый» вариант — для измерений ширины при wrap'е
    @property
    def primary(self) -> LoadedVariant:
        return self.variants[0]


# ============================================================
#   ЗАГРУЗКА
# ============================================================
def load_font_pool(cfg: RenderConfig) -> FontPool:
    """Грузит все enabled-варианты из cfg.font.variants во все размеры."""
    active = [v for v in cfg.font.variants if v.enabled and v.path]
    if not active:
        raise RuntimeError(
            "Не задано ни одного шрифта. "
            "Добавь хотя бы один файл в группе «Шрифт»."
        )

    dpi = cfg.page.dpi
    sizes_mm = {
        "normal": cfg.font.size_mm,
        "h1":     cfg.font.size_h1_mm,
        "h2":     cfg.font.size_h2_mm,
        "h3":     cfg.font.size_h3_mm,
    }

    loaded: List[LoadedVariant] = []
    for v in active:
        fonts: Dict[str, ImageFont.FreeTypeFont] = {}
        for kind, mm in sizes_mm.items():
            size_px = mm_to_px(mm, dpi)
            try:
                fonts[kind] = ImageFont.truetype(v.path, size=size_px)
            except Exception as e:
                raise RuntimeError(
                    f"Не удалось загрузить шрифт {v.path}: {e}"
                )
        loaded.append(LoadedVariant(path=v.path, weight=v.weight, fonts=fonts))

    return FontPool(loaded)
````

## File: handwriter/render/tokens.py
````python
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
````

## File: requirements.txt
````
PyQt6>=6.6
Pillow>=10.0
pyphen>=0.14
````

## File: handwriter/config/__init__.py
````python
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
````

## File: handwriter/config/human.py
````python
"""Параметры «человечности» — все случайные отклонения от машинописного вида."""
from dataclasses import dataclass


@dataclass
class HumanConfig:
    # ----- символы -----
    jitter_pos_x:        float = 0.4    # было 1.5
    jitter_pos_y:        float = 0.6    # было 2.0
    jitter_rot:          float = 1.2    # было 2.5 (градусы)
    char_size_jitter:    float = 0.03   # было 0.08 (±доля от размера)
    char_baseline_drift: float = 0.4    # было 1.0 (px)

    # ----- слова -----
    word_rot_jitter:       float = 0.8  # было 1.5
    word_size_jitter:      float = 0.02 # было 0.04
    word_baseline_jitter:  float = 0.5  # было 1.2

    # ----- строки -----
    line_wave_amplitude:    float = 0.6 # было 1.5
    line_wave_frequency:    float = 0.008  # было 0.012
    space_width_jitter:     float = 0.10
    letter_spacing_jitter:  float = 0.15

    # ----- начало строки -----
    line_start_jitter_mm: float = 1.0
    line_start_drift_mm:  float = 0.3

    # ----- множественные шрифты -----
    font_mix_unit: str = "word"     # "char" | "word" | "line"
````

## File: handwriter/config/text.py
````python
"""Параметры шрифта и чернил."""
from dataclasses import dataclass, field
from typing import List, Tuple


@dataclass
class FontVariant:
    """Один TTF/OTF файл в составе набора шрифтов.

    weight  — вес для случайного выбора (0..10). Больше = чаще.
    enabled — можно временно «выключить» вариант без удаления.
    """
    path:    str   = ""
    weight:  float = 1.0
    enabled: bool  = True


@dataclass
class FontConfig:
    """Шрифты задаются СПИСКОМ вариантов. При рендере для каждой
    буквы/слова/строки (см. HumanConfig.font_mix_unit) случайно
    выбирается один из enabled-вариантов пропорционально весу.

    Размер задаётся в мм (высота прописной буквы).
    """
    variants: List[FontVariant] = field(default_factory=list)

    # имитация жирного: рисуем дважды со смещением
    bold_offset_px: float = 0.6     # сдвиг копии (px)

    size_mm:    float = 4.0
    size_h1_mm: float = 8.0
    size_h2_mm: float = 6.0
    size_h3_mm: float = 5.0


@dataclass
class InkConfig:
    """Чернила: цвет, вариации, нажим, помарки."""
    colors: List[Tuple[int, int, int]] = field(default_factory=lambda: [
        (20, 30, 90)
    ])
    variation:       int   = 25
    pressure_chance: float = 0.08
    pressure_offset: float = 0.5
    fade_chance:     float = 0.05
    fade_alpha:      int   = 200
    smudge_chance:   float = 0.003
````

## File: handwriter/gui/main_window.py
````python
"""Главное окно приложения."""
from pathlib import Path
from typing import List, Optional

from PIL import Image
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter,
    QPushButton, QLabel, QFileDialog, QMessageBox, QPlainTextEdit,
    QTabWidget, QToolBar, QSpinBox, QCheckBox, QStatusBar, QProgressBar,
    QApplication
)
from PyQt6.QtGui import QAction, QDragEnterEvent, QDropEvent, QKeySequence
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QSettings

from ..config import RenderConfig
from ..config.text import FontVariant
from ..render import Renderer
from .settings import SettingsPanel
from .preview_widget import PreviewWidget
from ..export import export_png_series, export_pdf, open_in_explorer
from .export_dialog import ExportDialog, ExportOptions


DEMO_TEXT = """# Дневник Алексея

12 марта, поздний вечер.

Сегодня снова слышал шум за стеной. Старуха-соседка говорила, что в этом доме раньше жил доктор, который пропал без вести в 1923 году.

## Что нужно сделать

- Найти ключ от подвала
- Поговорить с настоятелем
- Проверить старые газеты в библиотеке

### Странности

Зеркало в коридоре снова повернулось само. Я точно помню, как ставил его лицом к стене.
"""


class RenderWorker(QThread):
    """Фоновый рендер, чтобы UI не подвисал."""
    finished_ok = pyqtSignal(list)            # list[PIL.Image]
    failed = pyqtSignal(str)
    progress = pyqtSignal(int, int)           # current, total

    def __init__(self, config: RenderConfig, md_text: str,
                 max_pages: Optional[int] = None, parent=None):
        super().__init__(parent)
        self.config = config
        self.md_text = md_text
        self.max_pages = max_pages

    def run(self):
        try:
            renderer = Renderer(self.config)
            pages = renderer.render(
                self.md_text,
                max_pages=self.max_pages,
                progress=lambda c, t: self.progress.emit(c, t),
            )
            self.finished_ok.emit(pages)
        except Exception as e:
            import traceback
            self.failed.emit(f"{e}\n\n{traceback.format_exc()}")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Handwriter — рукописный Markdown")
        self.resize(1400, 900)
        self.setAcceptDrops(True)

        self.config = RenderConfig()
        self.current_pages: List[Image.Image] = []
        self._worker: Optional[RenderWorker] = None

        # Дебаунс автопревью
        self._preview_timer = QTimer(self)
        self._preview_timer.setSingleShot(True)
        self._preview_timer.setInterval(400)
        self._preview_timer.timeout.connect(self._run_preview)

        self._build_ui()
        self._build_toolbar()
        self._build_statusbar()
        self._restore_settings()
        # стартовый рендер — после того как окно покажется
        QTimer.singleShot(100, self._run_preview)

    # ============================================================
    #   UI
    # ============================================================
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(splitter)

        # ----- Левая колонка: настройки -----
        self.settings_panel = SettingsPanel(self.config)
        self.settings_panel.setMinimumWidth(360)
        self.settings_panel.setMaximumWidth(500)
        self.settings_panel.changed.connect(self._on_settings_changed)
        splitter.addWidget(self.settings_panel)

        # ----- Центральная колонка: вкладки превью/редактор -----
        center = QTabWidget()
        self.preview = PreviewWidget()
        center.addTab(self.preview, "👁 Предпросмотр")

        self.editor = QPlainTextEdit()
        self.editor.setPlainText(DEMO_TEXT)
        self.editor.setPlaceholderText(
            "Введите Markdown здесь или перетащите .md-файл в окно..."
        )
        self.editor.textChanged.connect(self._schedule_preview)
        center.addTab(self.editor, "✏ Редактор Markdown")

        splitter.addWidget(center)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([400, 1000])

    def _build_toolbar(self):
        tb = QToolBar("Главная")
        tb.setMovable(False)
        self.addToolBar(tb)

        # --- Файл Markdown ---
        act_open = QAction("📂 Открыть .md", self)
        act_open.setShortcut(QKeySequence.StandardKey.Open)
        act_open.triggered.connect(self._open_md)
        tb.addAction(act_open)

        tb.addSeparator()

        # --- Превью ---
        act_preview = QAction("👁 Предпросмотр", self)
        act_preview.setShortcut(QKeySequence("F5"))
        act_preview.triggered.connect(self._run_preview)
        tb.addAction(act_preview)

        tb.addWidget(QLabel(" страниц: "))
        self.preview_pages_sb = QSpinBox()
        self.preview_pages_sb.setRange(1, 10)
        self.preview_pages_sb.setValue(2)
        tb.addWidget(self.preview_pages_sb)

        self.auto_preview_cb = QCheckBox("автопревью")
        self.auto_preview_cb.setChecked(True)
        tb.addWidget(self.auto_preview_cb)

        tb.addSeparator()

        # --- Полный рендер + экспорт ---
        act_render = QAction("⚙ Рендер и экспорт…", self)
        act_render.setToolTip("Полный рендер документа и экспорт в PNG / PDF (Ctrl+R)")
        act_render.setShortcut(QKeySequence("Ctrl+R"))
        act_render.triggered.connect(self._full_render_and_save)
        tb.addAction(act_render)

        tb.addSeparator()

        # --- Сброс к умолчанию ---
        act_reset = QAction("🔄 По умолчанию", self)
        act_reset.setToolTip("Сбросить все настройки к заводским")
        act_reset.triggered.connect(self._reset_defaults)
        tb.addAction(act_reset)

        tb.addSeparator()

        # --- Пресеты ---
        act_load_preset = QAction("📥 Загрузить пресет", self)
        act_load_preset.triggered.connect(self._load_preset)
        tb.addAction(act_load_preset)

        act_save_preset = QAction("💾 Сохранить пресет", self)
        act_save_preset.triggered.connect(self._save_preset)
        tb.addAction(act_save_preset)

        tb.addSeparator()

        # --- Зум превью ---
        act_fit = QAction("🔍 По размеру", self)
        act_fit.triggered.connect(self.preview.fit_to_window)
        tb.addAction(act_fit)

        act_reset_zoom = QAction("1:1", self)
        act_reset_zoom.triggered.connect(self.preview.reset_zoom)
        tb.addAction(act_reset_zoom)

    def _build_statusbar(self):
        self.status = QStatusBar()
        self.setStatusBar(self.status)

        self.progress = QProgressBar()
        self.progress.setMaximumWidth(220)
        self.progress.setVisible(False)
        self.status.addPermanentWidget(self.progress)

        self.status_label = QLabel("Готово.")
        self.status.addWidget(self.status_label)

    # ============================================================
    #   DRAG & DROP
    # ============================================================
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        added_fonts = 0
        for url in event.mimeData().urls():
            path = Path(url.toLocalFile())
            if not path.exists():
                continue
            suffix = path.suffix.lower()
            if suffix in (".ttf", ".otf"):
                self._add_font(path)
                added_fonts += 1
            elif suffix in (".md", ".markdown", ".txt"):
                self._load_md(path)
            elif suffix == ".json":
                self._apply_preset(path)

        if added_fonts:
            # пересоберём панель настроек, чтобы список шрифтов обновился
            self._rebuild_settings_panel()
            self.status_label.setText(f"Добавлено шрифтов: {added_fonts}")
            self._schedule_preview()

    # ============================================================
    #   ШРИФТ
    # ============================================================
    def _add_font(self, path: Path):
        """Добавляет шрифт в список вариантов (если ещё не добавлен)."""
        s = str(path)
        for v in self.config.font.variants:
            if v.path == s:
                return  # уже есть
        self.config.font.variants.append(
            FontVariant(path=s, weight=1.0, enabled=True)
        )

    # ============================================================
    #   MARKDOWN
    # ============================================================
    def _open_md(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Открыть Markdown", "",
            "Markdown (*.md *.markdown *.txt);;Все файлы (*)"
        )
        if path:
            self._load_md(Path(path))

    def _load_md(self, path: Path):
        try:
            text = path.read_text(encoding="utf-8")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось прочитать файл:\n{e}")
            return
        self.editor.setPlainText(text)
        self.status_label.setText(f"Загружен: {path.name}")

    # ============================================================
    #   ПРЕСЕТЫ
    # ============================================================
    def _save_preset(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить пресет", "preset.json",
            "JSON (*.json);;Все файлы (*)"
        )
        if not path:
            return
        try:
            self.config.save(Path(path))
            self.status_label.setText(f"Пресет сохранён: {Path(path).name}")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", str(e))

    def _load_preset(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Загрузить пресет", "",
            "JSON (*.json);;Все файлы (*)"
        )
        if path:
            self._apply_preset(Path(path))

    def _apply_preset(self, path: Path):
        try:
            new_cfg = RenderConfig.load(path)
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось загрузить пресет:\n{e}")
            return

        # Сохраняем шрифты, если в пресете их нет
        if not new_cfg.font.variants and self.config.font.variants:
            new_cfg.font.variants = list(self.config.font.variants)

        self.config = new_cfg
        self._rebuild_settings_panel()
        self.status_label.setText(f"Пресет применён: {path.name}")
        self._schedule_preview()

    def _reset_defaults(self):
        """Возвращает все настройки к заводским. Шрифты сохраняем."""
        ans = QMessageBox.question(
            self, "Сброс настроек",
            "Сбросить все настройки к значениям по умолчанию?\n"
            "Список шрифтов сохранится.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if ans != QMessageBox.StandardButton.Yes:
            return

        old_variants = list(self.config.font.variants)

        # Свежий конфиг = все default'ы из dataclass'ов
        self.config = RenderConfig()
        if old_variants:
            self.config.font.variants = old_variants

        self._rebuild_settings_panel()
        self.status_label.setText("Настройки сброшены к умолчанию.")
        self._schedule_preview()

    def _rebuild_settings_panel(self):
        """Пересоздаём панель настроек с новым конфигом."""
        old = self.settings_panel
        central_layout = self.centralWidget().layout()
        splitter = central_layout.itemAt(0).widget()  # QSplitter

        new_panel = SettingsPanel(self.config)
        new_panel.setMinimumWidth(360)
        new_panel.setMaximumWidth(500)
        new_panel.changed.connect(self._on_settings_changed)

        splitter.replaceWidget(0, new_panel)
        old.deleteLater()
        self.settings_panel = new_panel

    # ============================================================
    #   ПРЕВЬЮ / РЕНДЕР
    # ============================================================
    def _on_settings_changed(self):
        if self.auto_preview_cb.isChecked():
            self._schedule_preview()

    def _schedule_preview(self):
        """Запускаем с задержкой, чтобы не дёргать рендер при каждом нажатии."""
        if not self.auto_preview_cb.isChecked():
            return
        self._preview_timer.start()

    def _run_preview(self):
        if not self._check_ready():
            return
        self._start_render(
            md_text=self.editor.toPlainText() or DEMO_TEXT,
            max_pages=self.preview_pages_sb.value(),
            on_done=self._on_preview_done,
            label="Рендер превью..."
        )

    def _full_render_and_save(self):
        if not self._check_ready():
            return

        # запоминаем последнюю папку в QSettings
        s = QSettings()
        last_dir = s.value("last/export_dir", str(Path.home()))

        dlg = ExportDialog(
            self,
            default_dir=Path(last_dir),
            default_basename="handwritten",
        )
        if dlg.exec() != ExportDialog.DialogCode.Accepted:
            return

        self._export_options: ExportOptions = dlg.get_options()
        s.setValue("last/export_dir", str(self._export_options.out_dir))

        self._start_render(
            md_text=self.editor.toPlainText() or DEMO_TEXT,
            max_pages=self._export_options.max_pages,
            on_done=self._on_full_render_done,
            label="Полный рендер…",
        )

    def _check_ready(self) -> bool:
        """Проверяет, что есть хотя бы один enabled-вариант шрифта
        и его файл существует."""
        active = [v for v in self.config.font.variants
                  if v.enabled and v.path]
        if not active:
            QMessageBox.information(
                self, "Нужен шрифт",
                "Добавь хотя бы один шрифт в группе «🖋 Шрифты» "
                "(или перетащи .ttf в окно)."
            )
            return False
        missing = [v.path for v in active if not Path(v.path).exists()]
        if missing:
            QMessageBox.warning(
                self, "Шрифт(ы) не найдены",
                "Файлы не существуют:\n" + "\n".join(missing)
            )
            return False
        return True

    def _start_render(self, md_text, max_pages, on_done, label):
        if self._worker and self._worker.isRunning():
            self._worker.requestInterruption()
            self._worker.wait(200)

        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.status_label.setText(label)

        self._worker = RenderWorker(self.config, md_text, max_pages, self)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished_ok.connect(on_done)
        self._worker.failed.connect(self._on_render_failed)
        self._worker.start()

    def _on_progress(self, current: int, total: int):
        if total > 0:
            self.progress.setRange(0, total)
            self.progress.setValue(current)

    def _on_preview_done(self, pages: List[Image.Image]):
        self.current_pages = pages
        self.progress.setVisible(False)
        self.status_label.setText(f"Готово: {len(pages)} стр. в превью.")
        self.preview.show_pages(pages, spread=len(pages) > 1)

    def _on_full_render_done(self, pages: List[Image.Image]):
        self.progress.setVisible(False)
        opts: ExportOptions = self._export_options

        try:
            saved_paths: List[Path] = []
            pdf_path: Optional[Path] = None

            if opts.format in ("png", "both"):
                saved_paths = export_png_series(
                    pages, opts.out_dir, opts.basename
                )

            if opts.format in ("pdf", "both"):
                pdf_path = opts.out_dir / f"{opts.basename}.pdf"
                export_pdf(pages, pdf_path, dpi=opts.pdf_dpi)

            # сводка
            msg_lines = [f"Готово: {len(pages)} стр."]
            if saved_paths:
                msg_lines.append(f"PNG: {len(saved_paths)} файлов")
            if pdf_path:
                msg_lines.append(f"PDF: {pdf_path.name}")
            self.status_label.setText(" · ".join(msg_lines))

            QMessageBox.information(
                self, "Экспорт завершён",
                f"Сохранено в:\n{opts.out_dir}\n\n" + "\n".join(msg_lines[1:])
            )

            if opts.open_after:
                # PDF в приоритете, иначе папка
                target = pdf_path if pdf_path else opts.out_dir
                open_in_explorer(target)

            self.current_pages = pages
            self.preview.show_pages(pages[:2], spread=len(pages) > 1)
        except Exception as e:
            import traceback
            QMessageBox.critical(
                self, "Ошибка экспорта",
                f"{e}\n\n{traceback.format_exc()}"
            )

    def _on_render_failed(self, message: str):
        self.progress.setVisible(False)
        self.status_label.setText("Ошибка рендера.")
        QMessageBox.critical(self, "Ошибка рендера", message)

    # ============================================================
    #   ПЕРСИСТЕНТНОСТЬ ОКНА
    # ============================================================
    def _restore_settings(self):
        """Восстанавливаем геометрию окна и последний список шрифтов."""
        s = QSettings()
        geom = s.value("window/geometry")
        if geom:
            self.restoreGeometry(geom)

        # список последних шрифтов: пути через '|', веса через ';'
        # формат: "path1|weight1;path2|weight2"
        last = s.value("last/font_variants", "", type=str)
        if last:
            restored = []
            for chunk in last.split(";"):
                if not chunk:
                    continue
                parts = chunk.split("|")
                path = parts[0]
                weight = float(parts[1]) if len(parts) > 1 else 1.0
                if Path(path).exists():
                    restored.append(
                        FontVariant(path=path, weight=weight, enabled=True)
                    )
            if restored:
                self.config.font.variants = restored
                self._rebuild_settings_panel()

    def closeEvent(self, event):
        s = QSettings()
        s.setValue("window/geometry", self.saveGeometry())

        # сохраняем список шрифтов
        serialized = ";".join(
            f"{v.path}|{v.weight}"
            for v in self.config.font.variants
            if v.path
        )
        s.setValue("last/font_variants", serialized)
        super().closeEvent(event)
````

## File: handwriter/gui/settings/font_group.py
````python
"""Группа: шрифты — список вариантов + размеры (в мм).

Шрифты задаются СПИСКОМ. Для каждой буквы/слова/строки рендер выбирает
случайный вариант пропорционально весу. Это создаёт эффект «живого» почерка.
"""
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel,
    QCheckBox, QDoubleSpinBox, QFileDialog, QFrame, QComboBox,
)

from ...config.text import FontVariant
from .widgets import Group, make_int, make_float


def build_font_group(cfg, on_change) -> Group:
    g = Group(
        "🖋 Шрифты",
        "Можно добавить несколько шрифтов. Рендер случайно выбирает вариант "
        "пропорционально весу — для каждой буквы, слова или строки."
    )

    # ----- список вариантов -----
    g.add_subtitle("Список шрифтов")
    list_widget = _FontListWidget(cfg, on_change)
    g.add(list_widget)

    # переключатель «единицы микса»
    g.add(_make_mix_unit_combo(cfg, on_change))

    g.add_separator()

    F = cfg.font

    g.add_subtitle("Размер букв")
    g.add(make_float("Обычный",      F.size_mm,
                     lambda v: setattr(F, "size_mm", v), on_change,
                     minimum=1, maximum=50, suffix="мм", step=0.2, decimals=1))
    g.add(make_float("Заголовок H1", F.size_h1_mm,
                     lambda v: setattr(F, "size_h1_mm", v), on_change,
                     minimum=1, maximum=80, suffix="мм", step=0.2, decimals=1))
    g.add(make_float("Заголовок H2", F.size_h2_mm,
                     lambda v: setattr(F, "size_h2_mm", v), on_change,
                     minimum=1, maximum=80, suffix="мм", step=0.2, decimals=1))
    g.add(make_float("Заголовок H3", F.size_h3_mm,
                     lambda v: setattr(F, "size_h3_mm", v), on_change,
                     minimum=1, maximum=80, suffix="мм", step=0.2, decimals=1))

    g.add_separator()
    g.add_subtitle("Имитация жирного (рисуется со смещением)")
    g.add(make_float("Смещение копии",  F.bold_offset_px,
                     lambda v: setattr(F, "bold_offset_px", v), on_change,
                     minimum=0, maximum=3, step=0.1, decimals=1, suffix="px"))

    return g


# ============================================================
#   Выпадашка «единица микса»
# ============================================================
def _make_mix_unit_combo(cfg, on_change) -> QWidget:
    """Где меняется шрифт: на каждой букве / слове / строке."""
    row = QWidget()
    h = QHBoxLayout(row)
    h.setContentsMargins(0, 0, 0, 0)

    label = QLabel("Менять шрифт на каждом:")
    combo = QComboBox()
    combo.addItem("символе",  "char")
    combo.addItem("слове",    "word")
    combo.addItem("строке",   "line")

    # установим текущее значение
    idx = combo.findData(cfg.human.font_mix_unit)
    combo.setCurrentIndex(idx if idx >= 0 else 1)

    def on_pick(i):
        cfg.human.font_mix_unit = combo.itemData(i)
        on_change()

    combo.currentIndexChanged.connect(on_pick)
    h.addWidget(label)
    h.addWidget(combo, 1)
    return row


# ============================================================
#   Виджет «список вариантов шрифта»
# ============================================================
class _FontListWidget(QWidget):
    """Компактный редактор списка FontVariant.

    Каждая строка: [✓] filename.ttf  [вес ___] [×]
    Снизу — кнопка «➕ Добавить шрифт…».
    """

    def __init__(self, cfg, on_change):
        super().__init__()
        self.cfg = cfg
        self.on_change = on_change

        self._outer = QVBoxLayout(self)
        self._outer.setContentsMargins(0, 0, 0, 0)
        self._outer.setSpacing(2)

        # контейнер со списком вариантов
        self._rows_host = QVBoxLayout()
        self._rows_host.setContentsMargins(0, 0, 0, 0)
        self._rows_host.setSpacing(2)
        self._outer.addLayout(self._rows_host)

        # кнопка добавления
        btn_add = QPushButton("➕  Добавить шрифт…")
        btn_add.clicked.connect(self._on_add)
        self._outer.addWidget(btn_add)

        self._rebuild()

    # ---------- rendering ----------
    def _clear_rows(self):
        while self._rows_host.count():
            item = self._rows_host.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

    def _rebuild(self):
        self._clear_rows()
        variants = self.cfg.font.variants
        if not variants:
            empty = QLabel("Список пуст — добавьте хотя бы один шрифт.")
            empty.setStyleSheet("color: #a44; padding: 4px;")
            self._rows_host.addWidget(empty)
            return
        for i, v in enumerate(variants):
            self._rows_host.addWidget(self._make_row(i, v))

    def _make_row(self, idx: int, v: FontVariant) -> QWidget:
        from PyQt6.QtWidgets import QSlider

        row = QFrame()
        row.setFrameShape(QFrame.Shape.StyledPanel)

        outer = QVBoxLayout(row)
        outer.setContentsMargins(6, 4, 6, 4)
        outer.setSpacing(3)

        # ---------- верх: [✓] имя [✕] ----------
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(6)

        chk = QCheckBox()
        chk.setChecked(v.enabled)
        chk.setToolTip("Включить/выключить вариант")
        chk.toggled.connect(lambda val, vv=v: self._set_enabled(vv, val))
        top.addWidget(chk)

        name = QLabel(Path(v.path).name if v.path else "(не задан)")
        name.setToolTip(v.path)
        name.setStyleSheet("font-weight: 500;")
        top.addWidget(name, 1)

        btn_del = QPushButton("✕")
        btn_del.setFixedWidth(24)
        btn_del.setFixedHeight(22)
        btn_del.setToolTip("Удалить вариант")
        btn_del.clicked.connect(lambda _, i=idx: self._on_remove(i))
        top.addWidget(btn_del)

        outer.addLayout(top)

        # ---------- низ: вес [—■——————] 1.5 ----------
        bot = QHBoxLayout()
        bot.setContentsMargins(24, 0, 4, 0)
        bot.setSpacing(8)

        lbl_w = QLabel("вес")
        lbl_w.setStyleSheet("color: #888;")
        bot.addWidget(lbl_w)

        # слайдер: 0..50 (т.к. шаг 0.1), показываем как float
        sld = QSlider(Qt.Orientation.Horizontal)
        sld.setRange(0, 50)              # 0.0 .. 5.0
        sld.setSingleStep(1)
        sld.setPageStep(5)
        sld.setValue(int(round(v.weight * 10)))
        bot.addWidget(sld, 1)

        val_lbl = QLabel(f"{v.weight:.1f}")
        val_lbl.setMinimumWidth(28)
        val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        val_lbl.setStyleSheet("color: #444;")
        bot.addWidget(val_lbl)

        def _on_slide(raw, vv=v, lbl=val_lbl):
            w = raw / 10.0
            lbl.setText(f"{w:.1f}")
            self._set_weight(vv, w)

        sld.valueChanged.connect(_on_slide)

        outer.addLayout(bot)
        return row

    # ---------- handlers ----------
    def _set_enabled(self, v: FontVariant, val: bool):
        v.enabled = val
        self.on_change()

    def _set_weight(self, v: FontVariant, val: float):
        v.weight = val
        self.on_change()

    def _on_remove(self, idx: int):
        if 0 <= idx < len(self.cfg.font.variants):
            self.cfg.font.variants.pop(idx)
            self._rebuild()
            self.on_change()

    def _on_add(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Выберите файлы шрифтов",
            "",
            "Шрифты (*.ttf *.otf);;Все файлы (*.*)",
        )
        if not paths:
            return
        for p in paths:
            self.cfg.font.variants.append(FontVariant(path=p, weight=1.0, enabled=True))
        self._rebuild()
        self.on_change()
````

## File: handwriter/gui/settings/human_group.py
````python
"""Группа: «человечность» — все случайные джиттеры рукописи."""
from .widgets import Group, make_float, make_int, make_check


def build_human_group(cfg, on_change) -> Group:
    g = Group(
        "✍ Эффекты рукописи",
        "Случайные отклонения, делающие текст похожим на живой почерк. "
        "Все значения — амплитуды (max отклонение в обе стороны)."
    )
    H = cfg.human

    g.add_subtitle("Отдельные буквы")
    g.add(make_float("Сдвиг по X",         H.jitter_pos_x,
                     lambda v: setattr(H, "jitter_pos_x", v), on_change,
                     minimum=0, maximum=10, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Сдвиг по Y",         H.jitter_pos_y,
                     lambda v: setattr(H, "jitter_pos_y", v), on_change,
                     minimum=0, maximum=10, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Поворот буквы",      H.jitter_rot,
                     lambda v: setattr(H, "jitter_rot", v), on_change,
                     minimum=0, maximum=15, suffix="°", step=0.1, decimals=2))
    g.add(make_float("Колебание размера",  H.char_size_jitter,
                     lambda v: setattr(H, "char_size_jitter", v), on_change,
                     minimum=0, maximum=0.5, step=0.01, decimals=3))
    g.add(make_float("Дрейф базовой линии", H.char_baseline_drift,
                     lambda v: setattr(H, "char_baseline_drift", v), on_change,
                     minimum=0, maximum=10, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Разрядка между буквами", H.letter_spacing_jitter,
                     lambda v: setattr(H, "letter_spacing_jitter", v), on_change,
                     minimum=0, maximum=5, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Разброс ширины пробела", H.space_width_jitter,
                     lambda v: setattr(H, "space_width_jitter", v), on_change,
                     minimum=0, maximum=1, step=0.01, decimals=3))

    g.add_separator()
    g.add_subtitle("Слова")
    g.add(make_float("Поворот слова",       H.word_rot_jitter,
                     lambda v: setattr(H, "word_rot_jitter", v), on_change,
                     minimum=0, maximum=10, suffix="°", step=0.1, decimals=2))
    g.add(make_float("Сдвиг слова по Y",    H.word_baseline_jitter,
                     lambda v: setattr(H, "word_baseline_jitter", v), on_change,
                     minimum=0, maximum=10, suffix="px", step=0.1, decimals=2))

    g.add_separator()
    g.add_subtitle("Строки")
    g.add(make_float("Случайный старт строки", H.line_start_jitter_mm,
                     lambda v: setattr(H, "line_start_jitter_mm", v), on_change,
                     minimum=0, maximum=5, suffix="мм", step=0.1, decimals=2))
    g.add(make_float("Систем. уклон к низу",   H.line_start_drift_mm,
                     lambda v: setattr(H, "line_start_drift_mm", v), on_change,
                     minimum=-5, maximum=5, suffix="мм", step=0.1, decimals=2))
    g.add(make_float("Амплитуда волны",        H.line_wave_amplitude,
                     lambda v: setattr(H, "line_wave_amplitude", v), on_change,
                     minimum=0, maximum=10, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Частота волны",          H.line_wave_frequency,
                     lambda v: setattr(H, "line_wave_frequency", v), on_change,
                     minimum=0, maximum=0.1, step=0.001, decimals=4))
    g.add_separator()
    g.add_subtitle("Переносы слов")

    
    HY = cfg.hyphen
    g.add(make_check("Включить переносы",        HY.enabled,
                     lambda v: setattr(HY, "enabled", v), on_change))
    g.add(make_float("Шанс переноса",            HY.hyphen_chance,
                     lambda v: setattr(HY, "hyphen_chance", v), on_change,
                     minimum=0, maximum=1, step=0.05, decimals=2))
    g.add(make_int(  "Мин. длина слова",         HY.min_word_length,
                     lambda v: setattr(HY, "min_word_length", v), on_change,
                     minimum=3, maximum=20))
    g.add(make_int(  "Мин. букв до переноса", HY.min_left,
                     lambda v: setattr(HY, "min_left", v), on_change,
                     minimum=1, maximum=10))
    g.add(make_int(  "Мин. букв после переноса", HY.min_right,
                     lambda v: setattr(HY, "min_right", v), on_change,
                     minimum=1, maximum=10))
    return g
````

## File: handwriter/render/glyphs.py
````python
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
````

## File: .gitignore
````
examples/
output/
presets/

assets/

__pycache__/
*.py[codz]
*$py.class
*.pyc

# C extensions
*.so
````

## File: handwriter/render/__init__.py
````python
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
````
