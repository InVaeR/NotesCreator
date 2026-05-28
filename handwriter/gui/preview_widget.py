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