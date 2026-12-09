"""Wybór zamówień klienta i trwały lokalny kontekst rozmowy."""

from collections.abc import Callable
from typing import cast

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.prezentacja_wiadomosci import data_wiadomosci
from vexlab.gui.producenci import Uruchom
from vexlab.przypadki_uzycia.allegro import SesjaAllegro
from vexlab.przypadki_uzycia.powiazania_rozmow import PowiazZamowienieRozmowy
from vexlab.przypadki_uzycia.wiadomosci_allegro import WatekAllegro
from vexlab.przypadki_uzycia.zamowienia_allegro import StronaZamowien, ZamowienieAllegro


class WyborZamowienia(QDialog):
    def __init__(
        self,
        uc: PowiazZamowienieRozmowy,
        uruchom: Uruchom,
        sesja: Callable[[], SesjaAllegro | None],
        s: SesjaAllegro,
        w: WatekAllegro,
        aktualne: Callable[[], bool],
        parent: QWidget,
    ):
        super().__init__(parent)
        self.uc, self.uruchom, self.sesja, self.s, self.w = uc, uruchom, sesja, s, w
        self.aktualne = aktualne
        self.zapisane: ZamowienieAllegro | None = None
        self.offset = 0
        self.zajete = False
        self.setWindowTitle("Powiąż zamówienie · " + w.login)
        self.resize(760, 550)
        box = QVBoxLayout(self)
        self.info = QLabel("Wybierz zamówienie klienta. Powiązanie będzie zapamiętane lokalnie.")
        self.info.setWordWrap(True)
        self.info.setTextFormat(Qt.TextFormat.PlainText)
        box.addWidget(self.info)
        self.lista = QListWidget()
        self.lista.setAccessibleName("Zamówienia rozmówcy")
        box.addWidget(self.lista, 1)
        self.wiecej = QPushButton("Wczytaj zamówienia klienta")
        self.wiecej.clicked.connect(self.pobierz)
        box.addWidget(self.wiecej)
        self.ident = QLineEdit()
        self.ident.setAccessibleName("Identyfikator zamówienia Allegro")
        self.ident.setPlaceholderText("Lub wklej pełny identyfikator zamówienia Allegro")
        box.addWidget(self.ident)
        self.lista.currentItemChanged.connect(self.wybor)
        actions = QHBoxLayout()
        self.zapisz = QPushButton("Powiąż i zapamiętaj")
        self.zapisz.setObjectName("primary")
        self.zapisz.setDefault(True)
        self.zapisz.clicked.connect(self.powiaz)
        actions.addWidget(self.zapisz)
        close = QPushButton("Zamknij")
        close.clicked.connect(self.reject)
        actions.addWidget(close)
        box.addLayout(actions)
        self.finished.connect(lambda: setattr(self, "zajete", False))

    def zywe(self) -> bool:
        return self.sesja() is self.s and self.aktualne() and self.isVisible()

    def wybor(self) -> None:
        item = self.lista.currentItem()
        if item:
            self.ident.setText(str(item.data(Qt.ItemDataRole.UserRole)))

    def stan(self, busy: bool) -> None:
        self.zajete = busy
        self.zapisz.setEnabled(not busy)
        self.wiecej.setEnabled(not busy)
        self.ident.setEnabled(not busy)
        self.lista.setEnabled(not busy)

    def blad(self, kod: str, text: str) -> None:
        if self.zywe():
            self.stan(False)
            self.info.setText(text)

    def pobierz(self) -> None:
        if self.zajete or not self.zywe():
            return
        self.stan(True)
        offset = self.offset

        def ok(value: object) -> None:
            if not self.zywe():
                return
            page = cast(StronaZamowien, value)
            for row in page.pozycje:
                item = QListWidgetItem(
                    f"{data_wiadomosci(row.kupiono or row.kiedy)} · {row.kwota}\n"
                    + " · ".join(p.nazwa for p in row.pozycje)
                    + "\n"
                    + row.id
                )
                item.setData(Qt.ItemDataRole.UserRole, row.id)
                self.lista.addItem(item)
            self.offset += len(page.pozycje)
            self.stan(False)
            self.wiecej.setEnabled(
                bool(page.pozycje) and self.offset < page.razem and self.offset <= 20000
            )
            self.wiecej.setText("Wczytaj kolejne zamówienia")
            self.info.setText(
                f"Wczytano {self.lista.count()} z {page.razem} zamówień klienta. "
                "Wybierz pozycję i zatwierdź."
            )

        self.uruchom(lambda: self.uc.kandydaci(self.s, self.w, offset), ok, self.blad)

    def powiaz(self) -> None:
        if self.zajete or not self.zywe():
            return
        ident = self.ident.text().strip()
        if not ident:
            self.info.setText("Wybierz zamówienie z listy lub wklej jego identyfikator.")
            return
        self.stan(True)

        def ok(value: object) -> None:
            if self.zywe():
                self.zapisane = cast(ZamowienieAllegro, value)
                self.accept()

        self.uruchom(lambda: self.uc.powiaz(self.s, self.w, ident), ok, self.blad)
