"""Trzy zwięzłe dymki w przeglądzie; pełny czat pozostaje w osobnym oknie."""

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import QFrame, QVBoxLayout

from vexlab.gui.dopasowane_podsumowania import TekstPodsumowania
from vexlab.gui.prezentacja_wiadomosci import data_wiadomosci, tekst_wiadomosci
from vexlab.przypadki_uzycia.wiadomosci_allegro import WiadomoscAllegro


class MiniCzatZamowienia(QFrame):
    wysokosc_tresci = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        self._bodies: list[TekstPodsumowania] = []
        self._pending = False
        self._rows: tuple[WiadomoscAllegro, ...] = ()
        self._plain = ""
        self._placeholder = "Brak wczytanych wiadomości."
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.box.setSpacing(3)
        self._renderuj()

    @property
    def pozycje(self) -> tuple[WiadomoscAllegro, ...]:
        return self._rows

    def setPlaceholderText(self, text: str) -> None:
        self._placeholder = text
        self._renderuj()

    def clear(self) -> None:
        self._rows = ()
        self._plain = ""
        self._renderuj()

    def ustaw(self, rows: tuple[WiadomoscAllegro, ...]) -> None:
        self._rows = rows[:3]
        self._plain = "\n\n".join(
            f"{r.autor}\n{data_wiadomosci(r.kiedy)}\n{tekst_wiadomosci(r.tekst)}"
            for r in reversed(self._rows)
        )
        self._renderuj()

    def setPlainText(self, text: str) -> None:
        self._rows = ()
        self._plain = text
        self._renderuj()

    def toPlainText(self) -> str:
        return self._plain

    def loadResource(self, typ: int, name: object) -> None:
        return None

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._zaplanuj()

    def _zaplanuj(self) -> None:
        if not self._pending:
            self._pending = True
            QTimer.singleShot(0, self, self._dopasuj)

    def _dopasuj(self) -> None:
        self._pending = False
        count = len(self._bodies)
        if not count:
            self.wysokosc_tresci.emit(84)
            return
        available = max(count * 18, self.height() - count * 20)
        limit = max(1, min(6, available // (count * 18)))
        natural = 40
        for body in self._bodies:
            needed = body.wymagane_linie(6)
            body.ustaw_linie(min(limit, needed))
            natural += 22 + needed * 18
        self.wysokosc_tresci.emit(natural)

    def _renderuj(self) -> None:
        self._bodies.clear()
        while self.box.count():
            item = self.box.takeAt(0)
            widget = item.widget() if item is not None else None
            if widget is not None:
                widget.hide()
                widget.deleteLater()
        if not self._rows:
            label = TekstPodsumowania(self._plain or self._placeholder, linie=2)
            label.setAccessibleName("Podgląd rozmowy")
            self.box.addWidget(label)
        for row in reversed(self._rows):
            bubble = QFrame()
            bubble.setObjectName("dymekKlienta" if row.rozmowca else "dymekSklepu")
            layout = QVBoxLayout(bubble)
            layout.setContentsMargins(5, 2, 5, 2)
            layout.setSpacing(0)
            author = TekstPodsumowania(row.autor + " · " + data_wiadomosci(row.kiedy))
            author.setObjectName("autorMiniCzatu")
            author.setFixedHeight(14)
            author.setAccessibleName("Autor i czas wiadomości")
            body = TekstPodsumowania(tekst_wiadomosci(row.tekst))
            body.setAccessibleName("Treść wiadomości")
            self._bodies.append(body)
            layout.addWidget(author)
            layout.addWidget(body)
            self.box.addWidget(bubble)
        self._zaplanuj()
        self.box.addStretch(1)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
