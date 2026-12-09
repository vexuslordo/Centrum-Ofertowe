"""Zwięzłe podsumowania bez przewijania, z dostępem do całego tekstu."""

from html import escape

from PySide6.QtCore import QEvent, QObject, QRect, QSize, Qt, QTimer
from PySide6.QtGui import (
    QColor,
    QKeyEvent,
    QMouseEvent,
    QPainter,
    QPaintEvent,
    QResizeEvent,
    QShowEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.tekst_podgladu import TekstPodgladu


def pokaz_pelny_tekst(parent: QWidget, title: str, text: str) -> QDialog:
    dialog = QDialog(parent)
    dialog.setWindowTitle(title)
    dialog.resize(720, 440)
    screen = parent.screen()
    if screen is not None:
        size = screen.availableGeometry().size()
        dialog.resize(min(720, size.width() - 40), min(440, size.height() - 40))
    box = QVBoxLayout(dialog)
    view = TekstPodgladu(escape(text).replace("\n", "<br>"))
    box.addWidget(view, 1)
    copy = QPushButton("Kopiuj całość")
    copy.clicked.connect(lambda: QApplication.clipboard().setText(text))
    close = QPushButton("Zamknij")
    close.clicked.connect(dialog.close)
    box.addWidget(copy)
    box.addWidget(close)
    dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    dialog.show()
    return dialog


class TekstPodsumowania(QLabel):
    """Pełny tekst w modelu/dostępności; na ekranie skrót z wielokropkiem."""

    def __init__(self, value: str = "", *, linie: int = 1) -> None:
        super().__init__(value)
        self.linie = linie
        self.zachowaj_podzial = False
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(18 * linie)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleDescription("Pełny tekst dostępny przez dwukrotne kliknięcie.")
        self.setText(value)

    def setText(self, text: str) -> None:
        super().setText(text)
        self.setToolTip(text + "\nKliknij dwukrotnie, aby otworzyć całość.")

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.pelny_podglad = pokaz_pelny_tekst(
                self, self.accessibleName() or "Pełny tekst", self.text()
            )
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            self.pelny_podglad = pokaz_pelny_tekst(
                self, self.accessibleName() or "Pełny tekst", self.text()
            )
            event.accept()
            return
        super().keyPressEvent(event)

    def ustaw_linie(self, lines: int) -> None:
        lines = max(1, lines)
        if lines != self.linie:
            self.linie = lines
            self.setFixedHeight(18 * lines)
            self.update()

    def _zawijane_linie(self, width: int, maximum: int) -> tuple[list[str], bool]:
        metrics = self.fontMetrics()
        paragraphs = self.text().splitlines() if self.zachowaj_podzial else [self.text()]
        result: list[str] = []
        for paragraph in paragraphs:
            text = " ".join(paragraph.split())
            while text:
                if len(result) >= maximum:
                    return result, True
                low, high = 0, len(text)
                while low < high:
                    mid = (low + high + 1) // 2
                    if metrics.horizontalAdvance(text[:mid]) <= width:
                        low = mid
                    else:
                        high = mid - 1
                end = low
                if end < len(text):
                    space = text.rfind(" ", 0, end + 1)
                    end = space if space > 0 else max(1, end)
                result.append(text[:end])
                text = text[end:].lstrip()
        return result or [""], False

    def wymagane_linie(self, maximum: int) -> int:
        lines, _ = self._zawijane_linie(max(1, self.width()), maximum)
        return len(lines)

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setFont(self.font())
        painter.setPen(self.palette().color(self.palette().ColorRole.WindowText))
        metrics = painter.fontMetrics()
        text = " ".join(self.text().split())
        width = max(1, self.width())
        if self.zachowaj_podzial:
            lines, overflow = self._zawijane_linie(width, self.linie)
            for i, line in enumerate(lines):
                if overflow and i == len(lines) - 1:
                    line = metrics.elidedText(line + " …", Qt.TextElideMode.ElideRight, width)
                painter.drawText(
                    QRect(0, i * 18, width, 18),
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                    line,
                )
            if self.hasFocus():
                painter.setPen(QColor("#3B82F6"))
                painter.drawRect(self.rect().adjusted(0, 0, -1, -1))
            return
        step = max(1, self.height() // self.linie)
        for row in range(self.linie):
            if row == self.linie - 1:
                line = metrics.elidedText(text, Qt.TextElideMode.ElideRight, width)
                text = ""
            else:
                low, high = 0, len(text)
                while low < high:
                    mid = (low + high + 1) // 2
                    if metrics.horizontalAdvance(text[:mid]) <= width:
                        low = mid
                    else:
                        high = mid - 1
                end = low
                if end < len(text):
                    space = text.rfind(" ", 0, end + 1)
                    end = space if space > 0 else max(1, end)
                line, text = text[:end], text[end:].lstrip()
            painter.drawText(
                QRect(0, row * step, width, step),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                line,
            )
        if self.hasFocus():
            painter.setPen(QColor("#3B82F6"))
            painter.drawRect(self.rect().adjusted(0, 0, -1, -1))


class KartaDostawy(QFrame):
    """Dostawa wykorzystuje wolną wysokość, ale nie rozpycha pozostałych sekcji."""

    def __init__(self) -> None:
        super().__init__()
        self._pola_dostawy: tuple[TekstPodsumowania, ...] = ()
        self._obserwowany_rodzic: QWidget | None = None
        self._zaplanowano = False
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)

    def minimumSizeHint(self) -> QSize:
        return QSize(0, 110)

    def ustaw_pola(self, fields: tuple[TekstPodsumowania, ...]) -> None:
        self._pola_dostawy = fields
        for field in fields:
            field.zachowaj_podzial = True
        self.dopasuj_linie()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if hasattr(self, "_zaplanowano"):
            self.dopasuj_linie()

    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        parent = self.parentWidget()
        if parent is not None and parent is not self._obserwowany_rodzic:
            if self._obserwowany_rodzic is not None:
                self._obserwowany_rodzic.removeEventFilter(self)
            self._obserwowany_rodzic = parent
            parent.installEventFilter(self)
        self.dopasuj_linie()

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        if event.type() in (QEvent.Type.Resize, QEvent.Type.LayoutRequest):
            self.dopasuj_linie()
        return False

    def dopasuj_linie(self) -> None:
        if not self._zaplanowano:
            self._zaplanowano = True
            QTimer.singleShot(0, self, self._dopasuj)

    def _dopasuj(self) -> None:
        self._zaplanowano = False
        box = self.layout()
        if box is None or not self._pola_dostawy:
            return
        fields = [
            f
            for f in self._pola_dostawy
            if (parent := f.parentWidget()) is not None and not parent.isHidden()
        ]
        if not fields:
            return
        required = sum(f.wymagane_linie(12) for f in fields) * 18 + 64
        host = self.parentWidget()
        room = 320
        if host is not None and (outer := host.layout()) is not None:
            room = host.height() - outer.spacing() * max(0, outer.count() - 2)
            for i in range(outer.count()):
                item = outer.itemAt(i)
                other = item.widget() if item is not None else None
                if other is not None and other is not self and not other.isHidden():
                    room -= other.height()
        target = max(64, min(320, required, room))
        if self.height() != target:
            self.setFixedHeight(target)
        header = box.itemAt(0)
        header_height = header.sizeHint().height() if header is not None else 0
        margins = box.contentsMargins()
        available = self.height() - margins.top() - margins.bottom() - header_height
        available -= box.spacing() * (len(fields) + 1)
        budget = max(len(fields), available // 18)
        needed = [f.wymagane_linie(budget) for f in fields]
        counts = [1] * len(fields)
        remaining = budget - len(fields)
        while remaining > 0:
            changed = False
            for i in range(len(fields)):
                if counts[i] < needed[i] and remaining:
                    counts[i] += 1
                    remaining -= 1
                    changed = True
            if not changed:
                break
        for field, lines in zip(fields, counts, strict=True):
            field.ustaw_linie(lines)
