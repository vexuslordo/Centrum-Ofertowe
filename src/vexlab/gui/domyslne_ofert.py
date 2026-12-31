"""Ustawienia początkowe nowych paczek, w obrębie wybranego konta Allegro."""

from collections.abc import Callable

from PySide6.QtGui import QShowEvent
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from shiboken6 import isValid

from vexlab.gui.producenci import Uruchom
from vexlab.gui.przelicznik_cen_allegro import WyborPrzelicznika
from vexlab.gui.tekst_podgladu import etykieta
from vexlab.przypadki_uzycia.allegro import BladAllegro, SesjaAllegro, kontynuacja_sesji
from vexlab.przypadki_uzycia.domyslne_ofert import DomyslneNowychOfert, DomyslneOfert
from vexlab.przypadki_uzycia.przelicznik_cen_allegro import PrzelicznikCen, RegulaKursowa
from vexlab.przypadki_uzycia.vat_allegro import StawkaVAT, UstawieniaVAT, normalizuj_vat


class DomyslneOfertPanel(QWidget):
    def __init__(
        self,
        serwis: DomyslneNowychOfert | None,
        sesja: Callable[[], SesjaAllegro | None],
        reguly: Callable[[SesjaAllegro], tuple[RegulaKursowa, ...]],
        uruchom: Uruchom,
    ) -> None:
        super().__init__()
        self.serwis, self.czytaj_sesje, self.reguly, self.uruchom = serwis, sesja, reguly, uruchom
        self._sesja: SesjaAllegro | None = None
        self._przelicznik: PrzelicznikCen | None = None
        self._busy = False
        self._wczytano = False
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(14)
        title = etykieta("Domyślne ustawienia nowych ofert Allegro")
        title.setObjectName("tytul")
        root.addWidget(title)
        root.addWidget(
            etykieta(
                "Zapis osobno dla konta i środowiska. Nowe paczki przejmą te wartości. "
                "Zmiany nie aktualizują otwartej paczki ani ofert na Allegro."
            )
        )
        self.konto = etykieta("Połącz konto Allegro w Integracjach.")
        root.addWidget(self.konto)
        form = QFormLayout()
        self.ilosc = QSpinBox()
        self.ilosc.setRange(0, 10000000)
        self.ilosc.setValue(1)
        self.ilosc.setAccessibleName("Domyślna ilość nowych ofert")
        form.addRow("Ilość na produkt", self.ilosc)
        self.waluta = QComboBox()
        self.waluta.setAccessibleName("Domyślna waluta bazowa nowych ofert")
        self.waluta.addItem("Pozostaw wybór w paczce", "")
        for code in ("PLN", "EUR", "CZK", "HUF"):
            self.waluta.addItem(code, code)
        form.addRow("Waluta, gdy paczka jej nie określa", self.waluta)
        root.addLayout(form)
        root.addWidget(etykieta("VAT według kraju — pozostaw puste, aby nie ustawiać domyślnie."))
        self.vat = QTableWidget(0, 2)
        self.vat.setHorizontalHeaderLabels(("Kraj (kod PL, CZ, SK…)", "VAT (%)"))
        self.vat.setAccessibleName("Domyślne stawki VAT według krajów")
        self.vat.horizontalHeader().setStretchLastSection(True)
        self.vat.setMaximumHeight(210)
        root.addWidget(self.vat)
        row = QHBoxLayout()
        self.dodaj = QPushButton("Dodaj kraj")
        self.dodaj.clicked.connect(lambda: self._wiersz("", ""))
        self.usun = QPushButton("Usuń zaznaczony kraj")
        self.usun.clicked.connect(lambda: self.vat.removeRow(self.vat.currentRow()))
        row.addWidget(self.dodaj)
        row.addWidget(self.usun)
        row.addStretch()
        root.addLayout(row)
        root.addWidget(
            etykieta(
                "Stawki będą sprawdzone z kategorią Allegro przed wysyłką. "
                "Rodzaj sprzedaży i zwolnienia uzupełnisz w VAT danej paczki."
            )
        )
        self.fx = etykieta("Przelicznik wyłączony")
        root.addWidget(self.fx)
        row = QHBoxLayout()
        self.wybierz = QPushButton("Wybierz przelicznik i rynki Allegro…")
        self.wybierz.clicked.connect(self.wybierz_przelicznik)
        self.wylacz = QPushButton("Wyłącz przelicznik")
        self.wylacz.clicked.connect(self._wylacz)
        row.addWidget(self.wybierz)
        row.addWidget(self.wylacz)
        row.addStretch()
        root.addLayout(row)
        root.addWidget(
            etykieta("Domyślny przelicznik jest stosowany tylko do paczek z cenami w PLN.")
        )
        buttons = QHBoxLayout()
        self.wczytaj = QPushButton("Wczytaj zapisane dla połączonego konta")
        self.wczytaj.clicked.connect(self.odczytaj)
        self.zapisz = QPushButton("Zapisz domyślne")
        self.zapisz.setObjectName("primary")
        self.zapisz.clicked.connect(self.zapisz_domyslne)
        self.reset = QPushButton("Przywróć początkowe")
        self.reset.clicked.connect(lambda: self.ustaw(DomyslneOfert()))
        for b in (self.wczytaj, self.reset, self.zapisz):
            buttons.addWidget(b)
        root.addLayout(buttons)
        self.status = etykieta("Wartości nie są wysyłane do Allegro.")
        root.addWidget(self.status)
        root.addStretch()
        self.ustaw(DomyslneOfert())

    def _wiersz(self, kraj: str, wartosc: str) -> None:
        i = self.vat.rowCount()
        self.vat.insertRow(i)
        self.vat.setItem(i, 0, QTableWidgetItem(kraj))
        self.vat.setItem(i, 1, QTableWidgetItem(wartosc))

    def _wylacz(self) -> None:
        self._przelicznik = None
        self.fx.setText("Przelicznik wyłączony")

    def ustaw(self, value: DomyslneOfert) -> None:
        self.ilosc.setValue(value.ilosc)
        self.waluta.setCurrentIndex(max(0, self.waluta.findData(value.waluta)))
        self.vat.setRowCount(0)
        for rate in value.vat.stawki if value.vat else ():
            self._wiersz(rate.kraj, rate.wartosc)
        if not value.vat:
            for kraj in ("PL", "CZ", "SK", "HU"):
                self._wiersz(kraj, "")
        self._przelicznik = value.przelicznik
        self.fx.setText(
            "Przelicznik zapisany • " + ", ".join(value.przelicznik.rynki)
            if value.przelicznik
            else "Przelicznik wyłączony"
        )

    def _aktualne(self, old: SesjaAllegro) -> bool:
        current = self.czytaj_sesje()
        return current is not None and kontynuacja_sesji(old, current)

    def odswiez_konto(self) -> None:
        current = self.czytaj_sesje()
        if (
            self.isVisible()
            and not self._busy
            and (
                not self._wczytano
                or self._sesja is None
                or current is None
                or not kontynuacja_sesji(self._sesja, current)
            )
        ):
            self.odczytaj()

    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        self.odswiez_konto()

    def odczytaj(self) -> None:
        session, service = self.czytaj_sesje(), self.serwis
        if self._busy:
            return
        if session is None or service is None:
            self.status.setText("Najpierw połącz konto Allegro w Ustawieniach → Integracje.")
            self._wczytano = False
            return
        self._busy = True
        self.setEnabled(False)
        self.konto.setText(f"Konto: {session.konto.login} • {session.srodowisko.value}")

        def done(value: object) -> None:
            if not isValid(self):
                return
            self._busy = False
            self.setEnabled(True)
            if not self._aktualne(session):
                self.status.setText("Zmieniono konto. Wczytaj ustawienia połączonego konta.")
                return
            if isinstance(value, DomyslneOfert):
                self._sesja, self._wczytano = session, True
                self.ustaw(value)
                self.status.setText("Wczytano zapisane wartości domyślne.")

        def error(code: str, message: str) -> None:
            if not isValid(self):
                return
            self._busy = False
            self.setEnabled(True)
            self._sesja, self._wczytano = session, True
            self.status.setText(message + " Możesz ustawić wartości i zapisać je ponownie.")

        self.uruchom(lambda: service.odczytaj(session), done, error)

    def wybierz_przelicznik(self) -> None:
        session = self.czytaj_sesje()
        if session is None or self._busy:
            self.status.setText("Najpierw połącz konto Allegro.")
            return
        dialog = WyborPrzelicznika(
            self,
            session,
            1,
            self._przelicznik,
            lambda: self.reguly(session),
            self.uruchom,
            lambda: self._aktualne(session),
        )
        if dialog.exec() == QDialog.DialogCode.Accepted and self._aktualne(session):
            self._przelicznik = dialog.wynik
            self.fx.setText("Przelicznik wybrany" if dialog.wynik else "Przelicznik wyłączony")
        dialog.deleteLater()

    def zapisz_domyslne(self) -> None:
        session, service = self._sesja, self.serwis
        if self._busy or session is None or service is None or not self._aktualne(session):
            self.status.setText("Wczytaj ustawienia aktualnie połączonego konta.")
            return
        rates = []
        try:
            for row in range(self.vat.rowCount()):
                code, rate = (self.vat.item(row, col) for col in (0, 1))
                if rate is None or not rate.text().strip():
                    continue
                rates.append(
                    StawkaVAT(
                        code.text().strip().upper() if code else "", normalizuj_vat(rate.text())
                    )
                )
            value = DomyslneOfert(
                self.ilosc.value(),
                UstawieniaVAT(tuple(rates)) if rates else None,
                self._przelicznik,
                str(self.waluta.currentData()),
            )
        except BladAllegro as exc:
            self.status.setText(str(exc))
            return
        self._busy = True
        self.setEnabled(False)

        def done(_: object) -> None:
            if not isValid(self):
                return
            self._busy = False
            self.setEnabled(True)
            self.status.setText(
                "Zapisano. Nowe paczki przejmą ustawienia; otwarta paczka pozostaje bez zmian."
            )

        def error(code: str, message: str) -> None:
            if not isValid(self):
                return
            self._busy = False
            self.setEnabled(True)
            self.status.setText(message)

        self.uruchom(lambda: service.zapisz(session, value), done, error)
