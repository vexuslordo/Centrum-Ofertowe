"""Rejestr producentów z własnym stanem odczytu i formularzem."""

from collections.abc import Callable
from pathlib import Path
from typing import cast
from uuid import UUID

from PySide6.QtCore import (
    QAbstractTableModel,
    QModelIndex,
    QPersistentModelIndex,
    QSortFilterProxyModel,
    Qt,
    Signal,
)
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMenu,
    QPushButton,
    QScrollArea,
    QSplitter,
    QTableView,
    QVBoxLayout,
    QWidget,
)
from shiboken6 import isValid

from vexlab.gui.design_system import ikona
from vexlab.gui.kafelek_kpi import KafelekKPI
from vexlab.gui.producenci_premium import (
    InspectorProducenta,
    KartaProducenta,
    RamkaInspectora,
    nazwa_kraju,
)
from vexlab.przypadki_uzycia.dokumenty_gpsr import DokumentyProducenta
from vexlab.przypadki_uzycia.producenci import (
    DaneProducenta,
    ProducentDTO,
    RejestrProducentow,
    WczytajLogoProducenta,
    kraje_producentow,
)
from vexlab.rdzen.kontrakty import BladTechniczny

Indeks = QModelIndex | QPersistentModelIndex
Uruchom = Callable[
    [Callable[[], object], Callable[[object], None], Callable[[str, str], None] | None], None
]


class ModelProducentow(QAbstractTableModel):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.producenci: list[ProducentDTO] = []

    def ustaw(self, producenci: list[ProducentDTO]) -> None:
        self.beginResetModel()
        self.producenci = producenci
        self.endResetModel()

    def rowCount(self, parent: Indeks | None = None) -> int:
        return 0 if parent is not None and parent.isValid() else len(self.producenci)

    def columnCount(self, parent: Indeks | None = None) -> int:
        return 0 if parent is not None and parent.isValid() else 3

    def data(self, index: Indeks, role: int = Qt.ItemDataRole.DisplayRole) -> object:
        if not index.isValid() or not 0 <= index.row() < len(self.producenci):
            return None
        p = self.producenci[index.row()]
        if role == Qt.ItemDataRole.DisplayRole:
            return (p.nazwa, "Aktywny" if p.aktywny else "Nieaktywny", str(p.id))[index.column()]
        if role in (Qt.ItemDataRole.ToolTipRole, Qt.ItemDataRole.AccessibleTextRole):
            return f"{p.nazwa}, {'aktywny' if p.aktywny else 'nieaktywny'}, ID: {p.id}"
        return None

    def headerData(
        self, section: int, orientation: Qt.Orientation, role: int = Qt.ItemDataRole.DisplayRole
    ) -> object:
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return ("Nazwa producenta", "Status", "Identyfikator")[section]
        return None


class FiltrProducentow(QSortFilterProxyModel):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.fraza = ""
        self.pokaz_nieaktywnych = True
        self.tylko_nieaktywni = False

    def ustaw(self, fraza: str, nieaktywni: bool) -> None:
        self.beginFilterChange()
        self.fraza = fraza.strip().casefold()
        self.pokaz_nieaktywnych = nieaktywni
        self.endFilterChange(QSortFilterProxyModel.Direction.Rows)

    def filterAcceptsRow(self, row: int, parent: Indeks) -> bool:
        model = cast(ModelProducentow, self.sourceModel())
        p = model.producenci[row]
        return (
            self.fraza
            in " ".join(
                (p.nazwa, p.kraj, nazwa_kraju(p.kraj), p.email, p.telefon, p.strona_www)
            ).casefold()
            and (p.aktywny or self.pokaz_nieaktywnych)
            and (not self.tylko_nieaktywni or not p.aktywny)
        )


class FormularzProducenta(QDialog):
    def __init__(
        self,
        producent: ProducentDTO | None,
        parent: QWidget,
        *,
        uruchom: Uruchom | None = None,
        wczytaj_logo: WczytajLogoProducenta | None = None,
    ) -> None:
        super().__init__(parent)
        self.producent = producent
        self._logo_serwis, self._uruchom = wczytaj_logo, uruchom
        self.logo_dane = producent.logo if producent else b""
        self.setWindowTitle("Edytuj producenta" if producent else "Dodaj producenta")
        self.setMinimumWidth(460)
        layout = QVBoxLayout(self)
        pola = QFormLayout()
        self.nazwa = QLineEdit(producent.nazwa if producent else "")
        self.nazwa.setAccessibleName("Nazwa producenta, wymagane")
        self.strona_www = QLineEdit(producent.strona_www if producent else "")
        self.strona_www.setPlaceholderText(
            "https://… — opcjonalny adres wpisywany przez użytkownika"
        )
        self.strona_www.setAccessibleName("Strona internetowa producenta, opcjonalna")
        self.kraj = QComboBox()
        self.kraj.setAccessibleName("Kraj producenta")
        self.kraj.addItem("Nie podano kraju", "")
        for code in kraje_producentow():
            self.kraj.addItem(
                f"{code} · {nazwa_kraju(code)}" if nazwa_kraju(code) != code else code, code
            )
        self.kraj.setCurrentIndex(max(0, self.kraj.findData(producent.kraj if producent else "")))
        self.email = QLineEdit(producent.email if producent else "")
        self.email.setMaxLength(254)
        self.email.setPlaceholderText("kontakt@producent.pl")
        self.email.setAccessibleName("E-mail producenta")
        self.telefon = QLineEdit(producent.telefon if producent else "")
        self.telefon.setMaxLength(40)
        self.telefon.setPlaceholderText("+48 …")
        self.telefon.setAccessibleName("Telefon producenta")
        self.aktywny = QCheckBox("Aktywny — dostępny do nowych przypisań")
        self.aktywny.setChecked(producent.aktywny if producent else True)
        pola.addRow("Nazwa *", self.nazwa)
        pola.addRow("Strona WWW", self.strona_www)
        pola.addRow("Kraj", self.kraj)
        pola.addRow("E-mail", self.email)
        pola.addRow("Telefon", self.telefon)
        pola.addRow(self.aktywny)
        layout.addLayout(pola)
        logo_row = QHBoxLayout()
        self.logo_podglad = QLabel()
        self.logo_podglad.setAccessibleName("Podgląd logo producenta")
        self.logo_podglad.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.logo_podglad.setFixedSize(80, 64)
        self.logo_podglad.setObjectName("logoInspectoraProducenta")
        logo_row.addWidget(self.logo_podglad)
        self.wczytaj_logo = QPushButton("Wczytaj logo…")
        self.wczytaj_logo.setEnabled(wczytaj_logo is not None and uruchom is not None)
        self.wczytaj_logo.clicked.connect(self._wybierz_logo)
        logo_row.addWidget(self.wczytaj_logo)
        self.usun_logo = QPushButton("Usuń logo")
        self.usun_logo.clicked.connect(self._usun_logo)
        logo_row.addWidget(self.usun_logo)
        logo_row.addStretch(1)
        layout.addLayout(logo_row)
        self._pokaz_logo()
        info_logo = QLabel("PNG, JPEG lub WebP do 8 MiB · zapisujemy małe logo do 128 KiB")
        info_logo.setObjectName("opis")
        info_logo.setWordWrap(True)
        layout.addWidget(info_logo)
        opis = QLabel(
            "Dezaktywacja nie usuwa producenta ani jego wcześniejszych przypisań do produktów."
        )
        opis.setWordWrap(True)
        opis.setObjectName("opis")
        layout.addWidget(opis)
        self.blad = QLabel()
        self.blad.setWordWrap(True)
        self.blad.setObjectName("ostrzezenie")
        self.blad.setAccessibleName("Błąd zapisu producenta")
        layout.addWidget(self.blad)
        self.przyciski = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        self.zapisz = self.przyciski.button(QDialogButtonBox.StandardButton.Save)
        self.zapisz.setText("Zapisz lokalnie")
        self.zapisz.setObjectName("primary")
        self.przyciski.button(QDialogButtonBox.StandardButton.Cancel).setText("Anuluj")
        self.przyciski.rejected.connect(self.reject)
        layout.addWidget(self.przyciski)
        self.nazwa.setFocus()

    def dane(self) -> DaneProducenta:
        return DaneProducenta(
            self.nazwa.text(),
            self.aktywny.isChecked(),
            self.strona_www.text(),
            kraj=str(self.kraj.currentData() or ""),
            email=self.email.text(),
            telefon=self.telefon.text(),
            logo=self.logo_dane,
        )

    def ustaw_zapis(self, trwa: bool) -> None:
        self.nazwa.setEnabled(not trwa)
        self.aktywny.setEnabled(not trwa)
        self.strona_www.setEnabled(not trwa)
        for field in (self.kraj, self.email, self.telefon):
            field.setEnabled(not trwa)
        self.wczytaj_logo.setEnabled(
            not trwa and self._logo_serwis is not None and self._uruchom is not None
        )
        self.usun_logo.setEnabled(not trwa and bool(self.logo_dane))
        self.przyciski.setEnabled(not trwa)
        self.zapisz.setText("Zapisywanie…" if trwa else "Zapisz lokalnie")

    def _pokaz_logo(self) -> None:
        self.logo_podglad.clear()
        pixmap = QPixmap()
        if self.logo_dane and pixmap.loadFromData(self.logo_dane, "PNG"):
            self.logo_podglad.setPixmap(
                pixmap.scaled(
                    72,
                    56,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        else:
            self.logo_podglad.setText("Brak logo")
        self.usun_logo.setEnabled(bool(self.logo_dane))

    def _usun_logo(self) -> None:
        self.logo_dane = b""
        self._pokaz_logo()

    def _wybierz_logo(self) -> None:
        service, uruchom = self._logo_serwis, self._uruchom
        if service is None or uruchom is None:
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Logo producenta", "", "Obrazy (*.png *.jpg *.jpeg *.webp)"
        )
        if not path:
            return
        self.ustaw_zapis(True)
        self.zapisz.setText("Przygotowywanie logo…")

        def gotowe(value: object) -> None:
            if not isValid(self):
                return
            self.logo_dane = cast(bytes, value)
            self.ustaw_zapis(False)
            self._pokaz_logo()
            self.blad.clear()

        uruchom(lambda: service.wykonaj(Path(path)), gotowe, self.pokaz_blad)

    def pokaz_blad(self, kod: str, komunikat: str) -> None:
        self.ustaw_zapis(False)
        self.blad.setText(komunikat)
        self.nazwa.setFocus()

    def reject(self) -> None:
        if self.zapisz.isEnabled():
            super().reject()


class StronaProducentow(QWidget):
    zmieniono = Signal()
    status = Signal(str)
    produkty = Signal(str)

    def __init__(
        self,
        rejestr: RejestrProducentow,
        uruchom: Uruchom,
        parent: QWidget,
        *,
        wczytaj_logo: WczytajLogoProducenta | None = None,
        dokumenty_gpsr: DokumentyProducenta | None = None,
    ) -> None:
        super().__init__(parent)
        self.dokumenty_gpsr = dokumenty_gpsr
        self.liczby_dokumentow: dict[UUID, int] = {}
        self._blad_dokumentow = ""
        self.dialog_dokumentow: QDialog | None = None
        self.rejestr = rejestr
        self.wczytaj_logo = wczytaj_logo
        self.uruchom = uruchom
        self.setObjectName("strona")
        self.formularz: FormularzProducenta | None = None
        self.tabela: QTableView
        self.liczby: dict[UUID, int] = {}
        self._wybrany: UUID | None = None
        self._odczyt = 0
        self._blad_odczytu: str | None = None
        self._wczytano = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        tytul = QLabel("Producenci")
        tytul.setObjectName("marka")
        naglowek = QHBoxLayout()
        naglowek.addWidget(tytul, 1)
        layout.addLayout(naglowek)
        opis = QLabel("Lokalny rejestr producentów • niezależny od dostawców i podmiotów GPSR")
        opis.setWordWrap(True)
        opis.setObjectName("opis")
        layout.addWidget(opis)
        pasek = QHBoxLayout()
        self.dodaj = QPushButton("Dodaj producenta")
        self.dodaj.setObjectName("primary")
        self.dodaj.clicked.connect(lambda: self.otworz_formularz(None))
        self.dodaj.setIcon(ikona("dodaj"))
        naglowek.addWidget(self.dodaj)
        self.edytuj = QPushButton("Edytuj")
        self.edytuj.setToolTip("Edytuj wybranego producenta")
        self.edytuj.clicked.connect(lambda: self.edytuj_indeks(self.tabela.currentIndex()))
        pasek.addWidget(self.edytuj)
        self.odswiez_przycisk = QPushButton("Odśwież")
        self.odswiez_przycisk.clicked.connect(self.odswiez)
        pasek.addWidget(self.odswiez_przycisk)
        pasek.addStretch()
        self.kpi: dict[str, KafelekKPI] = {}
        kpis = QHBoxLayout()
        for key, name, symbol, color in (
            ("wszyscy", "Wszyscy producenci", "Producenci", "#3B82F6"),
            ("aktywni", "Aktywni", "Aktywne oferty", "#22C55E"),
            ("nieaktywni", "Nieaktywni", "Historia operacji", "#EF4444"),
            ("produkty", "Powiązane produkty", "Produkty", "#06B6D4"),
        ):
            card = KafelekKPI(name, key, "Lokalny katalog", symbol=symbol, akcent=color)
            self.kpi[key] = card
            kpis.addWidget(card)
        layout.addLayout(kpis)
        filtry_akcje = pasek
        filtry = QHBoxLayout()
        self.szukaj = QLineEdit()
        self.szukaj.setPlaceholderText("Szukaj po nazwie, kraju lub kontakcie…")
        self.szukaj.setAccessibleName("Szukaj producenta po nazwie, kraju lub kontakcie")
        self.szukaj.setClearButtonEnabled(True)
        self.szukaj.textChanged.connect(self._filtruj)
        filtry.addWidget(self.szukaj, 1)
        self.nieaktywni = QCheckBox("Pokaż nieaktywnych")
        self.nieaktywni.setChecked(True)
        self.nieaktywni.toggled.connect(self._filtruj)
        filtry.addWidget(self.nieaktywni)
        self.stan = QComboBox()
        for name in ("Wszystkie statusy", "Aktywni", "Nieaktywni"):
            self.stan.addItem(name)
        self.stan.setAccessibleName("Status producenta")
        self.stan.currentIndexChanged.connect(self._status_filtra)
        filtry.addWidget(self.stan)
        self.nieaktywni.hide()
        self.sortowanie = QComboBox()
        self.sortowanie.addItems(["Nazwa A–Z", "Nazwa Z–A"])
        self.sortowanie.setAccessibleName("Sortowanie producentów")
        self.sortowanie.currentIndexChanged.connect(self._sortuj)
        filtry.addWidget(self.sortowanie)
        filtry.addLayout(filtry_akcje)
        layout.addLayout(filtry)
        self.info = QLabel("Odczyt jeszcze nie został wykonany.")
        self.info.setWordWrap(True)
        self.info.setObjectName("opis")
        layout.addWidget(self.info)
        self.model = ModelProducentow(self)
        self.filtr = FiltrProducentow(self)
        self.filtr.setSourceModel(self.model)
        self.filtr.setSortCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.tabela = QTableView()
        self.tabela.setAccessibleName("Rejestr producentów")
        self.tabela.setModel(self.filtr)
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela.verticalHeader().hide()
        self.tabela.verticalHeader().setDefaultSectionSize(46)
        self.tabela.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tabela.setSortingEnabled(True)
        self.tabela.sortByColumn(0, Qt.SortOrder.AscendingOrder)
        self.tabela.doubleClicked.connect(self.edytuj_indeks)
        self.tabela.horizontalHeader().hide()
        self.tabela.setColumnHidden(1, True)
        self.tabela.setColumnHidden(2, True)
        self.tabela.setShowGrid(False)
        self.tabela.setAlternatingRowColors(False)
        self.tabela.setMouseTracking(True)
        self.tabela.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.tabela.verticalHeader().setDefaultSectionSize(126)
        self.tabela.setItemDelegateForColumn(0, KartaProducenta(self.tabela, self._dane_karty))
        self.tabela.setObjectName("kartyProducentow")
        self.tabela.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tabela.customContextMenuRequested.connect(self._menu_karty)
        self.inspector = InspectorProducenta()
        self.inspector.edycja.connect(lambda: self.edytuj_indeks(self.tabela.currentIndex()))
        self.inspector.produkty.connect(self.produkty.emit)
        self.inspector.dokumenty.clicked.connect(self._dokumenty)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumWidth(310)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setWidget(self.inspector)
        right = RamkaInspectora()
        right.setObjectName("inspectorProducenta")
        scroll.viewport().setAutoFillBackground(False)
        self.inspector.setAutoFillBackground(False)
        right_box = QVBoxLayout(right)
        right_box.setContentsMargins(0, 0, 0, 12)
        right_box.setSpacing(8)
        right_box.addWidget(self.inspector.naglowek)
        right_box.addWidget(scroll, 1)
        actions = QHBoxLayout()
        actions.setContentsMargins(16, 0, 16, 0)
        actions.setSpacing(6)
        actions.addWidget(self.inspector.pokaz, 1)
        actions.addWidget(self.inspector.dokumenty, 1)
        actions.addWidget(self.inspector.usun)
        right_box.addLayout(actions)
        self.split = QSplitter()
        self.split.addWidget(self.tabela)
        self.split.addWidget(right)
        self.split.setChildrenCollapsible(False)
        self.split.setStretchFactor(0, 3)
        self.split.setStretchFactor(1, 2)
        self.split.setSizes([720, 480])
        layout.addWidget(self.split, 1)
        self.tabela.selectionModel().currentChanged.connect(self._szczegoly)
        self.edytuj.setEnabled(False)
        self._styl()

    def _dokumenty(self) -> None:
        from vexlab.gui.dokumenty_gpsr import DialogDokumentow

        p, service = self.inspector.producent, self.dokumenty_gpsr
        if p is None or service is None:
            return
        if self.dialog_dokumentow is not None:
            self.dialog_dokumentow.raise_()
            return
        dialog = DialogDokumentow(self, p, service, self.uruchom, self.odswiez)
        self.dialog_dokumentow = dialog

        def closed(_: int) -> None:
            self.dialog_dokumentow = None
            dialog.deleteLater()

        dialog.finished.connect(closed)
        dialog.setModal(True)
        dialog.open()

    def _menu_karty(self, punkt: object) -> None:
        from PySide6.QtCore import QPoint

        if not isinstance(punkt, QPoint):
            return
        index = self.tabela.indexAt(punkt)
        if not index.isValid():
            return
        self.tabela.setCurrentIndex(index)
        menu = QMenu(self)
        menu.addAction("Edytuj producenta", self.inspector.edytuj.click)
        menu.addAction("Pokaż produkty", self.inspector.pokaz.click)
        menu.addAction("Kopiuj identyfikator", self.inspector.kopiuj.click)
        menu.exec(self.tabela.viewport().mapToGlobal(punkt))
        menu.deleteLater()

    def _dane_karty(self, row: int) -> tuple[ProducentDTO, int | None]:
        index = self.filtr.mapToSource(self.filtr.index(row, 0))
        p = self.model.producenci[index.row()]
        return p, self.liczby.get(p.id, 0)

    def _szczegoly(self, *_: object) -> None:
        idx = self.tabela.currentIndex()
        if idx.isValid():
            p, liczba = self._dane_karty(idx.row())
            self._wybrany = p.id
            self.inspector.ustaw(p, liczba)
            self.inspector.ustaw_dokumenty(
                None if self._blad_dokumentow else self.liczby_dokumentow.get(p.id, 0),
                self.dokumenty_gpsr is not None,
            )
        else:
            self.inspector.ustaw(None, None)
        self.edytuj.setEnabled(idx.isValid())

    def _status_filtra(self) -> None:
        self.nieaktywni.blockSignals(True)
        self.nieaktywni.setChecked(self.stan.currentIndex() != 1)
        self.nieaktywni.blockSignals(False)
        self._filtruj()

    def _sortuj(self) -> None:
        self.tabela.sortByColumn(
            0,
            Qt.SortOrder.DescendingOrder
            if self.sortowanie.currentIndex()
            else Qt.SortOrder.AscendingOrder,
        )

    def _styl(self) -> None:
        surface = "palette(base)"
        muted = "palette(alternate-base)"
        self.setStyleSheet(f"""
            QTableView#kartyProducentow {{background:transparent;border:0;outline:0;
                selection-background-color:transparent;}}
            QTableView#kartyProducentow::item {{background:transparent;border:0;}}
            QFrame#inspectorProducenta {{background:{surface};border:0;border-radius:16px;}}
            QFrame#informacjaGPSR {{background:{muted};border:0;border-radius:12px;}}
            QLabel#monogramProducenta {{background:{muted};color:#3B82F6;
                border-radius:16px;font-size:26px;font-weight:700;}}
            QLabel#nazwaProducenta {{font-size:20px;font-weight:600;background:transparent;}}
            QLabel#nazwaInspectoraProducenta {{font-size:16px;font-weight:600;}}
            QLabel#logoInspectoraProducenta {{background:palette(window);border-radius:8px;}}
            QFrame#separatorInspectoraProducenta {{background:rgba(127,147,177,0.16);border:0;}}
            QLabel#statusGPSRProducenta {{background:#302817;color:#E6B75A;
                border-radius:9px;padding:3px 8px;font-size:10px;}}
            QPushButton#usunProducenta {{color:#EF7777;border:1px solid #63333B;
                border-radius:6px;padding:5px 8px;}}
            QWidget#trescInspectoraProducenta {{background:transparent;}}

        """)

    def odswiez(self) -> None:
        self._odczyt += 1
        numer = self._odczyt
        self.info.setText("Odczytywanie producentów…")
        self.uruchom(
            self._odczytaj_rejestr,
            lambda wynik: self._lista(numer, wynik),
            lambda kod, komunikat: self._blad(numer, komunikat),
        )

    def _odczytaj_rejestr(self) -> tuple[list[ProducentDTO], dict[UUID, int], dict[UUID, int], str]:
        rows, liczby = self.rejestr.lista(), self.rejestr.liczby_produktow()
        try:
            docs = self.dokumenty_gpsr.liczby() if self.dokumenty_gpsr else {}
            return rows, liczby, docs, ""
        except BladTechniczny as exc:
            return rows, liczby, {}, str(exc)

    def _lista(self, numer: int, wynik: object) -> None:
        if numer != self._odczyt:
            return
        self._wczytano = True
        self._blad_odczytu = None
        producenci, liczby, docs, warning = cast(
            tuple[list[ProducentDTO], dict[UUID, int], dict[UUID, int], str], wynik
        )
        self._blad_dokumentow = warning
        self.liczby_dokumentow = docs
        self.liczby = liczby
        self.model.ustaw(producenci)
        values = {
            "wszyscy": len(producenci),
            "aktywni": sum(p.aktywny for p in producenci),
            "nieaktywni": sum(not p.aktywny for p in producenci),
            "produkty": sum(liczby.get(p.id, 0) for p in producenci),
        }
        for key, value in values.items():
            self.kpi[key].liczba.setText(str(value))
        selected = next(
            (i for i in range(self.filtr.rowCount()) if self._dane_karty(i)[0].id == self._wybrany),
            0,
        )
        self.tabela.setCurrentIndex(self.filtr.index(selected, 0))
        self._szczegoly()
        self._opis()

    def _blad(self, numer: int, komunikat: str) -> None:
        if numer != self._odczyt:
            return
        if self._wczytano:
            komunikat += " Wyświetlono poprzedni odczyt producentów."
        self._blad_odczytu = komunikat
        self.info.setText(komunikat)
        self.status.emit(komunikat)

    def _filtruj(self) -> None:
        self.filtr.tylko_nieaktywni = self.stan.currentIndex() == 2
        self.filtr.ustaw(self.szukaj.text(), self.nieaktywni.isChecked())
        self._szczegoly()
        self._opis()

    def _opis(self) -> None:
        if self._blad_odczytu is not None:
            self.info.setText(self._blad_odczytu)
        elif not self._wczytano:
            return
        elif not self.model.producenci:
            self.info.setText("Brak producentów. Dodaj pierwszy rekord.")
        else:
            self.info.setText(
                f"Znaleziono {self.filtr.rowCount()} z {len(self.model.producenci)} producentów."
            )

        if self._blad_dokumentow:
            self.info.setText(self.info.text() + " Biblioteka GPSR: " + self._blad_dokumentow)

    def edytuj_indeks(self, indeks: Indeks) -> None:
        if not indeks.isValid():
            self.status.emit("Zaznacz producenta do edycji.")
            return
        wiersz = self.filtr.mapToSource(indeks).row()
        self.otworz_formularz(self.model.producenci[wiersz])

    def otworz_formularz(self, producent: ProducentDTO | None) -> None:
        if self.formularz is not None:
            self.formularz.raise_()
            return
        dialog = FormularzProducenta(
            producent, self, uruchom=self.uruchom, wczytaj_logo=self.wczytaj_logo
        )
        self.formularz = dialog
        dialog.setModal(True)
        dialog.przyciski.accepted.connect(lambda: self._zapisz(dialog))
        dialog.finished.connect(lambda: self._zwolnij(dialog))
        dialog.open()

    def _zwolnij(self, dialog: FormularzProducenta) -> None:
        if self.formularz is dialog:
            self.formularz = None
        dialog.deleteLater()

    def _zapisz(self, dialog: FormularzProducenta) -> None:
        dane = dialog.dane()
        producent = dialog.producent
        dialog.ustaw_zapis(True)

        def operacja() -> ProducentDTO:
            if producent is None:
                return self.rejestr.dodaj(dane)
            return self.rejestr.edytuj(producent.id, producent.wersja, dane)

        def zapisano(wynik: object) -> None:
            dialog.accept()
            self.odswiez()
            self.zmieniono.emit()

        self.uruchom(operacja, zapisano, dialog.pokaz_blad)
