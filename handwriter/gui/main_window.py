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
from ..render import Renderer
from .settings import SettingsPanel
from .preview_widget import PreviewWidget



DEMO_TEXT = """# Дневник Алексея

12 марта, поздний вечер.

Сегодня снова слышал шум за стеной. Старуха-соседка говорила, что в этом доме раньше жил доктор, который пропал без вести в 1923 году.

## Что нужно сделать

- Найти ключ от подвала
- Поговорить с настоятелем
- Проверить старые газеты в библиотеке

---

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

        # --- Шрифт ---
        act_font = QAction("🖋 Шрифт...", self)
        act_font.setShortcut(QKeySequence("Ctrl+F"))
        act_font.triggered.connect(self._pick_font)
        tb.addAction(act_font)

        self.font_label = QLabel("  Шрифт: не выбран  ")
        self.font_label.setStyleSheet("color: #c33; padding: 0 8px;")
        tb.addWidget(self.font_label)

        tb.addSeparator()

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
        act_render = QAction("⚙ Полный рендер + сохранить...", self)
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
        for url in event.mimeData().urls():
            path = Path(url.toLocalFile())
            if not path.exists():
                continue
            suffix = path.suffix.lower()
            if suffix in (".ttf", ".otf"):
                self._set_font(path)
            elif suffix in (".md", ".markdown", ".txt"):
                self._load_md(path)
            elif suffix == ".json":
                self._apply_preset(path)

    # ============================================================
    #   ШРИФТ
    # ============================================================
    def _pick_font(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Выбор шрифта", "",
            "Шрифты (*.ttf *.otf);;Все файлы (*)"
        )
        if path:
            self._set_font(Path(path))

    def _set_font(self, path: Path):
        self.config.font.path = str(path)
        self.font_label.setText(f"  Шрифт: {path.name}  ")
        self.font_label.setStyleSheet("color: #2a7; padding: 0 8px;")
        self._schedule_preview()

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

        # Сохраняем шрифт, если в пресете его нет
        if not new_cfg.font.path and self.config.font.path:
            new_cfg.font.path = self.config.font.path

        self.config = new_cfg
        self._rebuild_settings_panel()
        if self.config.font.path:
            self.font_label.setText(
                f"  Шрифт: {Path(self.config.font.path).name}  ")
            self.font_label.setStyleSheet("color: #2a7; padding: 0 8px;")
        self.status_label.setText(f"Пресет применён: {path.name}")
        self._schedule_preview()

    def _reset_defaults(self):
        """Возвращает все настройки к заводским. Шрифт сохраняем."""
        from PyQt6.QtWidgets import QMessageBox
        ans = QMessageBox.question(
            self, "Сброс настроек",
            "Сбросить все настройки к значениям по умолчанию?\n"
            "Выбранный шрифт сохранится.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if ans != QMessageBox.StandardButton.Yes:
            return

        old_font_path = self.config.font.path

        # Свежий конфиг = все default'ы из dataclass'ов
        self.config = RenderConfig()
        if old_font_path:
            self.config.font.path = old_font_path

        self._rebuild_settings_panel()
        self.status_label.setText("Настройки сброшены к умолчанию.")
        self._schedule_preview()

    def _rebuild_settings_panel(self):
        """Пересоздаём панель настроек с новым конфигом."""
        old = self.settings_panel
        splitter = old.parent().parent()  # QScrollArea -> viewport -> QSplitter? нет.
        # Безопасный путь: заменить через QSplitter напрямую
        # У нас панель — это первый child центрального QSplitter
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

        out_dir = QFileDialog.getExistingDirectory(
            self, "Куда сохранить страницы?"
        )
        if not out_dir:
            return
        self._output_dir = Path(out_dir)

        self._start_render(
            md_text=self.editor.toPlainText() or DEMO_TEXT,
            max_pages=None,
            on_done=self._on_full_render_done,
            label="Полный рендер..."
        )

    def _check_ready(self) -> bool:
        if not self.config.font.path:
            QMessageBox.information(
                self, "Нужен шрифт",
                "Сначала выбери шрифт (кнопка «🖋 Шрифт» или перетащи .ttf в окно)."
            )
            return False
        if not Path(self.config.font.path).exists():
            QMessageBox.warning(
                self, "Шрифт не найден",
                f"Файл не существует:\n{self.config.font.path}"
            )
            return False
        return True

    def _start_render(self, md_text, max_pages, on_done, label):
        if self._worker and self._worker.isRunning():
            # Прерываем предыдущий — для превью это нормально
            self._worker.requestInterruption()
            self._worker.wait(200)

        self.progress.setVisible(True)
        self.progress.setRange(0, 0)  # бесконечный, пока не пойдёт прогресс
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
        out = self._output_dir
        out.mkdir(parents=True, exist_ok=True)
        try:
            for i, img in enumerate(pages, 1):
                img.save(out / f"page_{i:03d}.png", "PNG")
            self.status_label.setText(
                f"Сохранено {len(pages)} стр. в {out}"
            )
            QMessageBox.information(
                self, "Готово",
                f"Сохранено {len(pages)} страниц в:\n{out}"
            )
            self.current_pages = pages
            self.preview.show_pages(pages[:2], spread=len(pages) > 1)
        except Exception as e:
            QMessageBox.warning(self, "Ошибка сохранения", str(e))

    def _on_render_failed(self, message: str):
        self.progress.setVisible(False)
        self.status_label.setText("Ошибка рендера.")
        QMessageBox.critical(self, "Ошибка рендера", message)

    # ============================================================
    #   ПЕРСИСТЕНТНОСТЬ ОКНА
    # ============================================================
    def _restore_settings(self):
        s = QSettings()
        geom = s.value("window/geometry")
        if geom:
            self.restoreGeometry(geom)
        last_font = s.value("last/font_path", "")
        if last_font and Path(last_font).exists():
            self._set_font(Path(last_font))

    def closeEvent(self, event):
        s = QSettings()
        s.setValue("window/geometry", self.saveGeometry())
        s.setValue("last/font_path", self.config.font.path)
        super().closeEvent(event)
