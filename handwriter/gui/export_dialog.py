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