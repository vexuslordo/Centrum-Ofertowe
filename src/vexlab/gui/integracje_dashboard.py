"""Karty kanałów i pasek statusu pokazują wyłącznie potwierdzony stan połączenia."""

from pathlib import Path

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.design_system import ikona_menu


def tekst(value: str, nazwa: str = "") -> QLabel:
    label = QLabel(value)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setObjectName(nazwa)
    label.setMinimumWidth(0)
    return label


def logo(nazwa: str) -> QWidget:
    host = QWidget()
    row = QHBoxLayout(host)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(5)
    znak = QLabel()
    if nazwa == "Allegro":
        plik = Path(__file__).with_name("zasoby") / "allegro-wordmark.svg"
        znak.setPixmap(QIcon(str(plik)).pixmap(98, 40))
    else:
        znak.setPixmap(ikona_menu("PrestaShop", True).pixmap(28, 28))
    row.addWidget(znak)
    if nazwa != "Allegro":
        napis = QLabel('Presta<span style="color:#DF0067">Shop</span>')
        napis.setObjectName("nazwaPrestaShop")
        row.addWidget(napis)
    row.addStretch()
    host.setAccessibleName(nazwa)
    host.setFixedHeight(42)
    return host


class KartaKanalu(QFrame):
    def __init__(self, nazwa: str) -> None:
        super().__init__()
        self.setObjectName("kartaKanalu")
        self.setMinimumWidth(0)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(14)
        layout.addWidget(logo(nazwa))
        self.status = tekst("●  Niepołączono", "statusKanalu")
        layout.addWidget(self.status)
        form = QGridLayout()
        form.setHorizontalSpacing(6)
        form.setVerticalSpacing(9)
        self.wartosci: list[QLabel] = []
        self.etykiety: list[QLabel] = []
        self._konto: str | None = None
        pola = (
            ("Konto:", "Oferty:", "Limit:")
            if nazwa == "Allegro"
            else ("Sklep:", "Produkty:", "Wersja:")
        )
        for i, pole in enumerate(pola):
            podpis = tekst(pole, "opis")
            self.etykiety.append(podpis)
            form.addWidget(podpis, i, 0)
            value = tekst("—")
            value.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self.wartosci.append(value)
            form.addWidget(value, i, 1)
        form.setColumnStretch(1, 1)
        layout.addLayout(form)
        layout.addStretch()
        self.ustaw(None)

    def ustaw_liczbe_ofert(self, liczba: int | None, *, aktywne: bool = False) -> None:
        self.etykiety[1].setText("Aktywne:" if aktywne else "Oferty:")
        self.wartosci[1].setText(str(liczba) if liczba is not None else "—")
        self.wartosci[1].setToolTip(
            "Liczba ofert ACTIVE całego konta z Allegro API."
            if aktywne
            else "Łączna liczba ofert kanału."
        )

    def ustaw(self, konto: str | None) -> None:
        if konto is None or konto != self._konto:
            self.wartosci[1].setText("—")
            self.wartosci[2].setText("—")
        self._konto = konto
        self.status.setText("●  Połączono" if konto is not None else "●  Niepołączono")
        self.status.setProperty("polaczono", konto is not None)
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)
        self.wartosci[0].setText(konto if konto is not None else "—")
        self.wartosci[0].setToolTip(konto or "Brak połączonego konta")
        self.wartosci[1].setToolTip("Nie pobrano łącznej liczby ofert/produktów tego kanału.")
        self.wartosci[2].setToolTip("Informacja nie została udostępniona przez integrację.")


class PanelIntegracji(QFrame):
    zarzadzaj = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("karta")
        self.setProperty("panelIntegracji", True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        header = QHBoxLayout()
        header.addWidget(tekst("Integracje", "tytul"))
        header.addStretch()
        self.zarzadzaj_przycisk = QPushButton("Zarządzaj")
        self.zarzadzaj_przycisk.setObjectName("zarzadzajIntegracjami")
        self.zarzadzaj_przycisk.clicked.connect(self.zarzadzaj.emit)
        header.addWidget(self.zarzadzaj_przycisk)
        layout.addLayout(header)
        cards = QHBoxLayout()
        cards.setSpacing(12)
        self.allegro = KartaKanalu("Allegro")
        self.presta = KartaKanalu("PrestaShop")
        self.presta.setToolTip("Integracja PrestaShop jest w przygotowaniu.")
        cards.addWidget(self.allegro, 1)
        cards.addWidget(self.presta, 1)
        layout.addLayout(cards, 1)


class PasekIntegracji(QWidget):
    allegro = Signal()
    presta = Signal()

    def __init__(self, dostepne: bool) -> None:
        super().__init__()
        self._presta: str | None = None
        self._presta_wdrozone = False
        self._konto: str | None = None
        self._dostepne = dostepne
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(14)
        self.status = tekst(
            "Niepołączono" if dostepne else "Integracje niewdrożone", "statusNaglowka"
        )
        row.addWidget(self.status)
        for nazwa, signal in (("Allegro", self.allegro), ("PrestaShop", self.presta)):
            b = QToolButton()
            b.setObjectName("kanalNaglowka")
            b.setText(nazwa)
            b.setAccessibleName(f"Otwórz {nazwa}")
            b.setToolTip(f"Otwórz {nazwa}")
            b.setIcon(ikona_menu(nazwa, True))
            b.setIconSize(QSize(22, 22))
            b.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
            b.clicked.connect(signal.emit)
            row.addWidget(b)
        self.ustaw(None, dostepne)

    def ustaw_presta(self, adres: str | None) -> None:
        self._presta, self._presta_wdrozone = adres, True
        self.ustaw(self._konto, self._dostepne)

    def ustaw(self, konto: str | None, dostepne: bool = True) -> None:
        self._konto, self._dostepne = konto, dostepne
        self.status.setText(
            f"●  Połączono: {konto}"
            if konto is not None
            else "●  Połączono: PrestaShop"
            if self._presta is not None
            else ("●  Niepołączono" if dostepne else "Integracje niewdrożone")
        )
        self.status.setToolTip(
            (f"Allegro: {konto}" if konto is not None else "Allegro: niepołączone")
            + (
                f" • PrestaShop: {self._presta} (odczyt)"
                if self._presta
                else " • PrestaShop: niepołączone"
                if self._presta_wdrozone
                else " • PrestaShop: integracja w przygotowaniu"
            )
        )
        self.status.setProperty("polaczono", konto is not None or self._presta is not None)
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)
