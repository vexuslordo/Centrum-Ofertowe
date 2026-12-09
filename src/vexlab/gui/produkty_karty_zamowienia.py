"""Karty pozycji: dopasowanie długich nazw i wyłącznie prezentacyjna suma pozycji."""

from PySide6.QtCore import QSize, Qt, QTimer, Signal
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QWidget

from vexlab.przypadki_uzycia.kwoty_zamowien import suma_pozycji as suma_pozycji


class ProduktyKartyZamowienia(QListWidget):
    """Wysokość każdej pozycji wynika z tekstu i dostępnej szerokości."""

    wysokosc_tresci = Signal(int)

    def __init__(self, *, dopasowane: bool = False) -> None:
        super().__init__()
        self._dopasowane = dopasowane
        self._zaplanowano = False

    def clear(self) -> None:
        super().clear()
        self._zaplanuj()

    def dodaj(self, widget: QWidget, description: str) -> None:
        item = QListWidgetItem()
        item.setToolTip(description)
        item.setData(Qt.ItemDataRole.AccessibleTextRole, description)
        self.addItem(item)
        self.setItemWidget(item, widget)
        self._zaplanuj()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if hasattr(self, "_zaplanowano"):
            self._zaplanuj()

    def _zaplanuj(self) -> None:
        if not self._zaplanowano:
            self._zaplanowano = True
            QTimer.singleShot(0, self, self._dopasuj)

    def _dopasuj(self) -> None:
        self._zaplanowano = False
        width = max(120, self.viewport().width() - 6)
        content_height = 0
        for i in range(self.count()):
            item = self.item(i)
            item.setHidden(False)
            widget = self.itemWidget(item)
            if widget is None:
                continue
            layout = widget.layout()
            natural = layout.totalHeightForWidth(width) if layout is not None else -1
            row_height = max(96 if self._dopasowane else 156, natural)
            content_height += row_height
            size = QSize(width, row_height)
            if item.sizeHint() != size:
                item.setSizeHint(size)
        self.wysokosc_tresci.emit(content_height + 48)
