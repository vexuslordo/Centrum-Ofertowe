"""Podgląd zamówień wybranej rozmowy i nawigacja do pełnej karty klienta."""

from collections.abc import Callable

from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtWidgets import QComboBox, QFrame, QPushButton, QVBoxLayout

from vexlab.gui.panele_wiadomosci import napis
from vexlab.gui.prezentacja_wiadomosci import data_wiadomosci
from vexlab.gui.producenci import Uruchom
from vexlab.gui.zamowienie_rozmowy import ZamowienieRozmowy
from vexlab.przypadki_uzycia.allegro import SesjaAllegro
from vexlab.przypadki_uzycia.powiazania_rozmow import DopasowaneZamowienia, PowiazZamowienieRozmowy
from vexlab.przypadki_uzycia.wiadomosci_allegro import WatekAllegro
from vexlab.przypadki_uzycia.zamowienia_allegro import ZamowienieAllegro


class PodgladZamowienSkrzynki(QFrame):
    otwarcie_zadane = Signal(object, str)
    powiazano = Signal(object)

    def __init__(
        self,
        uc: PowiazZamowienieRozmowy | None,
        uruchom: Uruchom,
        sesja: Callable[[], SesjaAllegro | None],
    ) -> None:
        super().__init__()
        self.uc, self.uruchom, self.sesja = uc, uruchom, sesja
        self._nr = 0
        self._row: WatekAllegro | None = None
        self._sesja: SesjaAllegro | None = None
        self._orders: dict[str, ZamowienieAllegro] = {}
        self._offset = 0
        self._trwa = False
        self._ponow_offset = 0
        self.setMinimumWidth(0)
        box = QVBoxLayout(self)
        box.setContentsMargins(20, 20, 20, 20)
        box.setSpacing(14)
        self.tytul = napis("Podgląd zamówienia")
        self.tytul.setStyleSheet("font-size:22px;font-weight:600;")
        box.addWidget(self.tytul)
        self.stan = napis("")
        box.addWidget(self.stan)
        self.lista = QComboBox()
        self.lista.setAccessibleName("Zamówienia wybranego klienta")
        self.lista.setMinimumWidth(0)
        self.lista.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.lista.currentIndexChanged.connect(self._pokaz)
        box.addWidget(self.lista)
        self.karta = ZamowienieRozmowy(pelna_wysokosc=True)
        self.karta.pelny.setText("Przejdź do karty klienta →")
        self.karta.odlacz.hide()
        self.karta.pelny_podglad_zadany.connect(self.otworz)
        self.karta.odswiezanie_zadane.connect(self.odswiez)
        box.addWidget(self.karta, 1)
        self.wiecej = QPushButton("Wczytaj więcej zamówień")
        self.wiecej.clicked.connect(lambda: self._pobierz(self._offset + 20))
        box.addWidget(self.wiecej)
        self.ponow = QPushButton("Spróbuj ponownie")
        self.ponow.clicked.connect(lambda: self._pobierz(self._ponow_offset))
        box.addWidget(self.ponow)
        self.otworz_przycisk = QPushButton("Otwórz pełną kartę klienta →")
        self.otworz_przycisk.setMinimumHeight(40)
        self.otworz_przycisk.clicked.connect(self.otworz)
        box.addWidget(self.otworz_przycisk)
        self.wyczysc()

    def wyczysc(self) -> None:
        self._nr += 1
        self._row = None
        self._sesja = None
        self._trwa = False
        self._orders.clear()
        self._offset = 0
        with QSignalBlocker(self.lista):
            self.lista.clear()
        self.lista.hide()
        self.karta.wyczysc()
        self.wiecej.hide()
        self.ponow.hide()
        self.otworz_przycisk.setEnabled(False)
        self.tytul.setText("Podgląd zamówienia")
        self.stan.setText("Wybierz klienta po lewej, aby zobaczyć jego zamówienie.")

    def wybierz(self, value: object) -> None:
        session = self.sesja()
        if not isinstance(value, WatekAllegro) or session is None:
            self.wyczysc()
            return
        if self._row == value and self._sesja is session:
            return
        self.wyczysc()
        self._row, self._sesja = value, session
        self.tytul.setText("Zamówienia · " + value.login)
        self.otworz_przycisk.setEnabled(True)
        self._pobierz(0)

    def odswiez(self) -> None:
        if not self._trwa:
            self._pobierz(0)

    def otworz(self) -> None:
        if self._row is not None and self._sesja is self.sesja():
            self.otwarcie_zadane.emit(self._row, str(self.lista.currentData() or ""))

    def _pobierz(self, offset: int) -> None:
        uc, row, session = self.uc, self._row, self._sesja
        if self._trwa or row is None or session is None or self.sesja() is not session:
            return
        if uc is None:
            self.stan.setText("Odczyt zamówień klienta nie jest dostępny.")
            return
        self._nr += 1
        nr = self._nr
        self._trwa = True
        self._ponow_offset = offset
        self.ponow.hide()
        self.wiecej.setEnabled(False)
        self.karta.odswiez.setEnabled(False)
        self.stan.setText("Pobieranie i automatyczne dopasowywanie zamówień klienta…")

        def aktualne() -> bool:
            return self._nr == nr and self._row == row and self.sesja() is session

        def ok(value: object) -> None:
            if not aktualne() or not isinstance(value, DopasowaneZamowienia):
                return
            self._trwa = False
            chosen = self.lista.currentData()
            if offset == 0:
                self._orders.clear()
            self._orders.update((r.id, r) for r in value.strona.pozycje)
            with QSignalBlocker(self.lista):
                self.lista.clear()
                for order in self._orders.values():
                    title = (
                        data_wiadomosci(order.kupiono or order.kiedy)
                        + " · "
                        + order.kwota
                        + " · …"
                        + order.id[-8:]
                    )
                    self.lista.addItem(title, order.id)
                    self.lista.setItemData(
                        self.lista.count() - 1, order.id, Qt.ItemDataRole.ToolTipRole
                    )
                index = self.lista.findData(chosen)
                if index >= 0:
                    self.lista.setCurrentIndex(index)
            self._offset = offset
            more = (
                len(value.strona.pozycje) == 20
                and offset + 20 < value.strona.razem
                and offset < 20000
            )
            self.wiecej.setVisible(more)
            self.wiecej.setEnabled(True)
            self.lista.setVisible(bool(self._orders))
            self.stan.setText(
                f"✓ Automatycznie powiązano zamówienia: {len(value.powiazania)}. "
                "Powiązania zostały zapisane."
                if value.strona.pozycje
                else "Brak zamówień tego klienta w odczycie Allegro."
            )
            self._pokaz()
            self.powiazano.emit(row)

        def error(kod: str, text: str) -> None:
            if not aktualne():
                return
            self._trwa = False
            self.stan.setText("Nie dopasowano zamówień: " + text)
            self.ponow.show()
            self.wiecej.setEnabled(True)
            self.karta.odswiez.setEnabled(bool(self._orders))

        self.uruchom(lambda: uc.dopasuj_automatycznie(session, row, offset), ok, error)

    def _pokaz(self) -> None:
        row = self._orders.get(str(self.lista.currentData() or ""))
        if row is None:
            self.karta.wyczysc()
            return
        self.karta.ustaw(row)
        self.karta.rozwin.setChecked(True)
