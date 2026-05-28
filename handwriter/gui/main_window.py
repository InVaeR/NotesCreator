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