"""Prowadzenie przez istniejące ustawienia tej samej paczki, bez drugiego planu wysyłki."""

from collections.abc import Callable
from typing import TYPE_CHECKING

from PySide6.QtCore import QEvent, QItemSelection, QItemSelectionModel, Qt, QTimer, Signal
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from shiboken6 import isValid

from vexlab.gui.design_system import ciemny_motyw_aplikacji
from vexlab.gui.stan_konfiguratora_paczki import KROKI, PunktRoboczy, postep
from vexlab.gui.uklad_konfiguracji_sprzedazy import karta, napis
from vexlab.gui.wiersze_nowych_ofert import WierszNowejOferty

if TYPE_CHECKING:
    from vexlab.gui.centrum_nowych_ofert import CentrumNowychOfert
    from vexlab.gui.nowe_szkice_allegro import DialogNowychSzkicow


class KonfiguratorPaczki(QWidget):
    zaawansowany = Signal()

    def __init__(self, centrum: "CentrumNowychOfert") -> None:
        super().__init__(centrum.page)
        self.centrum = centrum
        self.setObjectName("konfiguratorPaczki")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._synchronizacja = self._styl_w_trakcie = False
        self._zwarty: bool | None = None
        self._dialog: DialogNowychSzkicow | None = None
        self._lista_id: tuple[int, int] | None = None
        self._podsumowanie_id: tuple[object, ...] | None = None
        self.punkt: PunktRoboczy | None = None
        self._info_dialogu = ""
        self.krok = 0
        root = QVBoxLayout(self)
        self.root = root
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)
        header = QHBoxLayout()
        header.addWidget(napis("Konfigurator paczki", "tytulKonfiguratora"), 1)
        self.licznik = napis("Wczytaj paczkę, aby rozpocząć", "opisKonfiguratora")
        header.addWidget(self.licznik, 1)
        self.wstrzymaj = QPushButton("Wstrzymaj")
        self.wstrzymaj.clicked.connect(lambda: self.wykonaj("stop"))
        self.wstrzymaj.hide()
        header.addWidget(self.wstrzymaj)
        root.addLayout(header)
        self.kroki_grid = QGridLayout()
        self.kroki_grid.setSpacing(6)
        self.kroki: list[QPushButton] = []
        for i, (title, _) in enumerate(KROKI):
            button = QPushButton(f"{i + 1}. {title}")
            button.setCheckable(True)
            button.setObjectName("krokKonfiguratora")
            button.clicked.connect(lambda _checked=False, i=i: self.przejdz(i))
            self.kroki.append(button)
        root.addLayout(self.kroki_grid)
        scope = QHBoxLayout()
        etykieta_zakresu = napis("Zmieniasz:", "opisKonfiguratora")
        etykieta_zakresu.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        etykieta_zakresu.setFixedWidth(70)
        scope.addWidget(etykieta_zakresu)
        self.zakres = QComboBox()
        self.zakres.addItems(("Cała paczka", "Zaznaczone produkty", "Pojedynczy produkt"))
        self.zakres.setAccessibleName("Zakres ustawień konfiguratora")
        self.zakres.currentIndexChanged.connect(self.odswiez)
        scope.addWidget(self.zakres)
        self.produkt = QComboBox()
        self.produkt.setMinimumWidth(0)
        self.produkt.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.produkt.setMinimumContentsLength(12)
        self.produkt.setAccessibleName("Produkt konfigurowany pojedynczo")
        self.produkt.currentIndexChanged.connect(self.odswiez)
        scope.addWidget(self.produkt, 1)
        self.opis_zakresu = napis("", "opisKonfiguratora")
        scope.addWidget(self.opis_zakresu, 1)
        root.addLayout(scope)
        self.tytul_kroku = napis("", "naglowekKonfiguratora")
        self.opis_kroku = napis("", "opisKonfiguratora")
        root.addWidget(self.tytul_kroku)
        root.addWidget(self.opis_kroku)
        self.pages = QStackedWidget()
        self.grids: list[QGridLayout] = []
        self.karty: list[list[QWidget]] = [[] for _ in KROKI]
        for _ in KROKI:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.Shape.NoFrame)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            host = QWidget()
            host.setMinimumWidth(0)
            grid = QGridLayout(host)
            grid.setContentsMargins(0, 0, 4, 0)
            grid.setSpacing(12)
            self.grids.append(grid)
            scroll.setWidget(host)
            self.pages.addWidget(scroll)
        root.addWidget(self.pages, 1)
        self.aktywne: dict[str, QPushButton] = {}
        self._pola()
        self.komunikat = napis("", "opisKonfiguratora")
        self.komunikat.setAccessibleName("Stan konfiguracji paczki")
        self.komunikat.setMaximumHeight(42)
        root.addWidget(self.komunikat)
        footer = QGridLayout()
        self.footer = footer
        self.wstecz = QPushButton("← Wstecz")
        self.wstecz.clicked.connect(lambda: self.przejdz(self.krok - 1))
        footer.addWidget(self.wstecz, 0, 0)
        self.zapisz = QPushButton("Zapisz roboczo (sesja)")
        self.zapisz.clicked.connect(self.zapisz_roboczo)
        footer.addWidget(self.zapisz, 0, 1)
        self.przywroc = QPushButton("Przywróć robocze")
        self.przywroc.clicked.connect(self.przywroc_robocze)
        footer.addWidget(self.przywroc, 0, 2)
        self.zaawansowane = QPushButton("Tryb zaawansowany")
        self.zaawansowane.clicked.connect(self.zaawansowany.emit)
        footer.addWidget(self.zaawansowane, 0, 3)
        self.dalej = QPushButton("Dalej →")
        self.dalej.setObjectName("primaryKonfiguratora")
        self.dalej.clicked.connect(lambda: self.przejdz(self.krok + 1))
        footer.addWidget(self.dalej, 0, 4)
        root.addLayout(footer)
        for button in self.findChildren(QPushButton):
            button.setAutoDefault(False)
        centrum.timer.timeout.connect(self._odswiez_widoczny)
        centrum.page.paczka_gotowa.connect(lambda _: self.nowa_paczka())
        self._motyw()
        self.przejdz(0)
        app = QApplication.instance()
        if isinstance(app, QApplication):
            app.paletteChanged.connect(self._motyw)

    def _karta(self, step: int, title: str, detail: str = "") -> QVBoxLayout:
        frame, box = karta(title)
        if detail:
            box.addWidget(napis(detail, "opisKonfiguratora"))
        box.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.karty[step].append(frame)
        self.grids[step].addWidget(frame, len(self.karty[step]) - 1, 0)
        return box

    def _akcja(self, box: QVBoxLayout, key: str, text: str) -> QPushButton:
        button = QPushButton(text)
        button.clicked.connect(lambda: self.wykonaj(key))
        box.addWidget(button)
        self.aktywne[key] = button
        return button

    def _tabela(self, labels: tuple[str, ...]) -> QTableWidget:
        table = QTableWidget(0, len(labels))
        table.setHorizontalHeaderLabels(labels)
        table.setMinimumHeight(140)
        table.setShowGrid(False)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.verticalHeader().hide()
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        return table

    def _pola(self) -> None:
        base = self._karta(0, "Ustawienia paczki", "Waluta i domyślna ilość dotyczą całej paczki.")
        self.waluta, self.producent = QComboBox(), QComboBox()
        self.producent.setEditable(True)
        self.producent.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.producent.setMinimumContentsLength(8)
        self.producent.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.ilosc = QSpinBox()
        self.ilosc.setRange(0, 10_000_000)
        self.waluta.setAccessibleName("Waluta całej paczki")
        self.ilosc.setAccessibleName("Domyślna ilość całej paczki")
        self.producent.setAccessibleName("Producent lokalny całej paczki")
        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form.addRow("Waluta", self.waluta)
        form.addRow("Domyślna ilość", self.ilosc)
        form.addRow("Producent lokalny", self.producent)
        base.addLayout(form)
        self.lokalnie = QCheckBox("Zapisz produkty lokalnie przy wysyłce")
        base.addWidget(self.lokalnie)
        self.waluta.currentIndexChanged.connect(lambda: self._zmien_pole("waluta"))
        self.ilosc.valueChanged.connect(lambda: self._zmien_pole("ilosc"))
        self.producent.currentTextChanged.connect(lambda: self._zmien_pole("producent"))
        self.lokalnie.toggled.connect(lambda: self._zmien_pole("lokalnie"))
        self._akcja(base, "start", "Rozpocznij przygotowanie Allegro")
        self._akcja(base, "masowa", "Edytuj tytuły, ceny lub ilości w wybranym zakresie…")
        selection = self._karta(
            0, "Produkty paczki", "Dla zaznaczonego zakresu wybierz wiersze (Ctrl / Shift)."
        )
        self.lista = self._tabela(
            ("SKU", "Produkt / SKU / EAN", "Cena brutto", "Ilość", "Status", "Zdjęcie", "Kategoria")
        )
        self.lista.setColumnHidden(0, True)
        self.lista.verticalHeader().setDefaultSectionSize(82)
        header = self.lista.horizontalHeader()
        for col, width in ((2, 110), (3, 60), (4, 150), (5, 84), (6, 125)):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.Fixed)
            self.lista.setColumnWidth(col, width)
        delegate = WierszNowejOferty(
            self.lista,
            tytul=1,
            sku=0,
            status=4,
            ean=lambda row: self.centrum.oferty_widoku[row].ean,
            oznaczenie=self.centrum.odznaka_wiersza,
        )
        self.lista.setItemDelegateForColumn(1, delegate)
        self.lista.setItemDelegateForColumn(4, delegate)
        self.lista.verticalScrollBar().valueChanged.connect(lambda _: self._miniatury_listy())
        self.lista.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.lista.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.lista.itemSelectionChanged.connect(self.odswiez)
        selection.addWidget(self.lista, 1)
        self._akcja(selection, "import", "Wczytaj paczkę ZIP…")
        products = self._karta(
            1,
            "Dobór produktu",
            "Wybór z katalogu dotyczy jednej pozycji; nowa kategoria może objąć wybrany zakres.",
        )
        self.automatycznie = QCheckBox(
            "Dobierz kategorię Allegro osobno dla każdego produktu paczki"
        )
        self.automatycznie.toggled.connect(lambda: self._zmien_pole("automatycznie"))
        products.addWidget(self.automatycznie)
        self._akcja(products, "produkt", "Wybierz produkt z katalogu dla jednej pozycji…")
        self._akcja(products, "kategorie_auto", "Dobierz kategorie przez Allegro…")
        self._akcja(products, "nowy", "Wybierz kategorię nowego produktu…")
        self._akcja(products, "aktualizuj", "Aktualizuj istniejące oferty z paczki…")
        parameters = self._karta(
            2,
            "Parametry i EAN",
            "Parametry zbiorcze wymagają jednej kategorii. Zmieniane pola wybierzesz w formularzu.",
        )
        self._akcja(parameters, "parametry", "Uzupełnij parametry wybranego zakresu…")
        self._akcja(parameters, "parametr_jeden", "Dane pojedynczej oferty…")
        gpsr = self._karta(
            3,
            "Producent i bezpieczeństwo",
            "Dane z ustawień konta Allegro oraz własne instrukcje produktu.",
        )
        self._akcja(gpsr, "gpsr", "Ustaw GPSR…")
        shipping = self._karta(
            4,
            "Dostawa i warunki sprzedaży",
            "Cennik, czas wysyłki, lokalizacja nadania, zwroty, reklamacje i faktura.",
        )
        self._akcja(shipping, "dostawa", "Ustaw dostawę i warunki…")
        pricing = self._karta(
            5,
            "Ceny wybranego zakresu",
            "Każdy produkt zachowuje własną cenę. VAT i przelicznik są opcjonalne.",
        )
        self._akcja(pricing, "masowa_ceny", "Edytuj ceny…")
        self._akcja(pricing, "rabat", "Ustaw rabat procentowy…")
        tax = self._karta(5, "Rynki i podatki")
        self._akcja(tax, "vat", "VAT według krajów…")
        self._akcja(tax, "przelicznik", "Przelicznik cen…")
        validation = self._karta(6, "Sprawdzenie przed wysyłką")
        self.kompletne = QCheckBox("Przygotuj komplet danych do publikacji")
        self.kompletne.toggled.connect(lambda: self._zmien_pole("kompletne"))
        validation.addWidget(self.kompletne)
        self.wynik = napis("", "opisKonfiguratora")
        validation.addWidget(self.wynik)
        self._akcja(validation, "sprawdz", "Sprawdź paczkę przed wysyłką")
        self._akcja(validation, "podglad", "Kontrola danych i braków przed wysyłką…")
        self._akcja(validation, "wyslij", "Wyślij szkice — potwierdź…").setObjectName(
            "primaryKonfiguratora"
        )
        self._akcja(validation, "wyniki", "Sprawdź wyniki wcześniejszych żądań")
        retries = QHBoxLayout()
        for key, text in (
            ("popraw_bledne", "Popraw błędne…"),
            ("ponow_poprawione", "Ponów poprawione…"),
        ):
            button = QPushButton(text)
            button.clicked.connect(lambda _checked=False, key=key: self.wykonaj(key))
            retries.addWidget(button)
            self.aktywne[key] = button
        validation.addLayout(retries)
        pilot = QHBoxLayout()
        for key, text in (("proba", "Wyślij małą partię…"), ("po_probie", "Wyślij pozostałe…")):
            button = QPushButton(text)
            button.clicked.connect(lambda _checked=False, key=key: self.wykonaj(key))
            pilot.addWidget(button)
            self.aktywne[key] = button
        validation.addLayout(pilot)
        results = self._karta(
            6,
            "Podsumowanie produktów",
            "Gotowość pochodzi z bieżącego planu. Końcowa wysyłka może pominąć pozycje z błędami.",
        )
        self.tabela = self._tabela(("SKU", "Cena × ilość", "Stan / powód"))
        results.addWidget(self.tabela, 1)

    def dialog(self) -> "DialogNowychSzkicow | None":
        d = self.centrum.osadzenie.dialog
        return d if d is not None and isValid(d) else None

    def wiersze(self) -> tuple[int, ...]:
        d = self.dialog()
        n = len(d.oferty if d else self.centrum.page.oferty)
        if self.zakres.currentIndex() == 0:
            return tuple(range(n))
        if self.zakres.currentIndex() == 2:
            i = self.produkt.currentIndex()
            return (i,) if 0 <= i < n else ()
        return tuple(sorted({i.row() for i in self.lista.selectedIndexes() if i.row() < n}))

    def _ustaw_zakres(self, d: "DialogNowychSzkicow") -> bool:
        rows = self.wiersze()
        if not rows:
            self.komunikat.setText(
                "Zaznacz produkty w pierwszym kroku. Pusty zakres nie oznacza całej paczki."
            )
            return False
        c = self.centrum
        c.szukaj.clear()
        c._filtr("wszystkie")
        d.filtr.setCurrentIndex(0)
        model = d.tabela.selectionModel()
        selection = QItemSelection()
        start = previous = rows[0]
        for i in rows[1:]:
            if i != previous + 1:
                selection.select(
                    d.tabela.model().index(start, 0), d.tabela.model().index(previous, 0)
                )
                start = i
            previous = i
        selection.select(d.tabela.model().index(start, 0), d.tabela.model().index(previous, 0))
        model.select(
            selection,
            QItemSelectionModel.SelectionFlag.ClearAndSelect
            | QItemSelectionModel.SelectionFlag.Rows,
        )
        model.setCurrentIndex(
            d.tabela.model().index(rows[0], 1), QItemSelectionModel.SelectionFlag.NoUpdate
        )
        return True

    def wykonaj(self, key: str) -> None:
        d = self.dialog()
        if key == "import":
            self.centrum.page.wczytaj_paczke.click()
            return
        if d is None:
            self.centrum.page.przygotuj_allegro.click()
            d = self.dialog()
        if d is None:
            self.komunikat.setText("Połącz konto Allegro i rozpocznij przygotowanie paczki.")
            return
        if key == "stop":
            d.anuluj.click()
            self.odswiez()
            return
        if key == "start":
            self.odswiez()
            return
        if d.trwa or d.nieaktualny or not self._ustaw_zakres(d):
            return
        one = len(self.wiersze()) == 1
        if key in {"produkt", "parametr_jeden"} and not one:
            self.komunikat.setText("Ta akcja dotyczy jednej pozycji. Wybierz pojedynczy produkt.")
            return
        actions: dict[str, Callable[[], None]] = {
            "produkt": d.wybierz_produkt,
            "aktualizuj": d.aktualizuj_z_paczki,
            "nowy": d.nowy_produkt,
            "kategorie_auto": d.dobierz_kategorie_paczki,
            "parametry": lambda: d.uzupelnij(True),
            "parametr_jeden": d.uzupelnij,
            "gpsr": d.ustaw_sprzedaz,
            "dostawa": lambda: d.ustaw_sprzedaz(1),
            "vat": d.ustaw_vat,
            "przelicznik": d.ustaw_przelicznik,
            "rabat": d.rabaty.otworz,
            "masowa": d.edytuj_masowo,
            "masowa_ceny": d.edytuj_masowo,
            "sprawdz": d.sprawdz_przycisk.click,
            "podglad": d.podglad_wysylki_przycisk.click,
            "wyslij": d.utworz_przycisk.click,
            "wyniki": d.wynik_przycisk.click,
            "popraw_bledne": d.popraw_bledne,
            "ponow_poprawione": d.ponow_poprawione,
            "proba": d.wyslij_probe,
            "po_probie": d.wyslij_po_probie,
        }
        if key == "wyslij" and (
            not d.utworz_przycisk.isEnabled() or not any(d._mozna_wyslac(i) for i in self.wiersze())
        ):
            return
        actions[key]()
        self.komunikat.setText(d.info.text())
        self.komunikat.setToolTip(d.info.text())
        self.odswiez()

    def _zmien_pole(self, key: str) -> None:
        if self._synchronizacja:
            return
        d = self.dialog()
        if d is None or d.trwa or d.nieaktualny:
            return
        if key == "waluta":
            d.waluta.setCurrentIndex(d.waluta.findData(self.waluta.currentData()))
        elif key == "ilosc":
            d.ilosc.setValue(self.ilosc.value())
        elif key == "producent":
            d.producent_lokalny.setEditText(self.producent.currentText())
        else:
            target = {
                "lokalnie": d.zapis_lokalny,
                "automatycznie": d.automatyczny_dobor,
                "kompletne": d.kompletny,
            }[key]
            source = {
                "lokalnie": self.lokalnie,
                "automatycznie": self.automatycznie,
                "kompletne": self.kompletne,
            }[key]
            target.setChecked(source.isChecked())
        self.odswiez()

    def zapisz_roboczo(self) -> None:
        d = self.dialog()
        if d is None or d.trwa or d.nieaktualny:
            return
        self.punkt = PunktRoboczy.zapamietaj(d, self.krok)
        if d.wznowienie is not None:
            d.zapisz_wznowienie(self.krok)
            self.komunikat.setText("Zapisywanie konfiguracji na dysku…")
            return
        self.przywroc.setEnabled(True)
        self.komunikat.setText(
            "Zachowano punkt konfiguracji Allegro w tej sesji. "
            "Zniknie po zakończeniu przygotowania lub zamknięciu programu."
        )

    def przywroc_robocze(self) -> None:
        d = self.dialog()
        if d is not None and d.wznowienie is not None:
            d.wczytaj_wznowienie(self.przejdz)
            return
        if d is None or self.punkt is None or not self.punkt.przywroc(d):
            self.komunikat.setText(
                "Nie można przywrócić punktu podczas operacji, po zmianie konta "
                "lub po wysłaniu pozycji."
            )
            return
        self.przejdz(self.punkt.krok)
        self.komunikat.setText(
            "Przywrócono robocze ustawienia Allegro. Ponownie sprawdź plan przed wysyłką."
        )
        self.odswiez()

    def nowa_paczka(self) -> None:
        self.komunikat.clear()
        self.punkt = None
        self._lista_id = None
        self.zakres.setCurrentIndex(0)
        self.przejdz(0)

    def przejdz(self, krok: int) -> None:
        self.krok = max(0, min(len(KROKI) - 1, krok))
        d = self.dialog()
        if d is not None:
            d._krok_wznowienia = self.krok
        self.pages.setCurrentIndex(self.krok)
        self.tytul_kroku.setText(f"{self.krok + 1}. {KROKI[self.krok][0]}")
        self.opis_kroku.setText(KROKI[self.krok][1])
        for i, button in enumerate(self.kroki):
            button.setChecked(i == self.krok)
        self.wstecz.setEnabled(self.krok > 0)
        self.dalej.setVisible(self.krok < len(KROKI) - 1)
        self.odswiez()

    @staticmethod
    def _oznacz_krok(button: QPushButton, text: str, complete: bool) -> None:
        button.setText(text)
        if button.property("gotowy") != complete:
            button.setProperty("gotowy", complete)
            button.style().unpolish(button)
            button.style().polish(button)

    def _miniatury_listy(self) -> None:
        if not self.lista.isVisible():
            return
        d = self.dialog()
        offers = d.oferty if d else self.centrum.page.oferty
        images = d.obrazy if d else self.centrum.page.obrazy_tabeli
        for row, offer in enumerate(offers):
            if not self.lista.visualRect(self.lista.model().index(row, 5)).intersects(
                self.lista.viewport().rect()
            ):
                continue
            url = next(iter(offer.zdjecia), "") or next(
                (e.adres for section in offer.sekcje for e in section if e.typ == "obraz"), ""
            )
            old = self.lista.cellWidget(row, 5)
            if old is not None and old.property("adresMiniatury") == url:
                continue
            image = images.obraz(url)
            image.setProperty("adresMiniatury", url)
            if not url:
                image.setText("—")
                image.setAccessibleName("Brak zdjęcia produktu")
            self.lista.setCellWidget(row, 5, image)

    def _odswiez_widoczny(self) -> None:
        if self.isVisible():
            self.odswiez()

    def odswiez(self) -> None:
        if self._synchronizacja:
            return
        self._synchronizacja = True
        try:
            d = self.dialog()
            if d is not self._dialog:
                self._dialog = d
                self.punkt = None
                self._info_dialogu = ""
                self.komunikat.clear()
                self._lista_id = self._podsumowanie_id = None
            offers = d.oferty if d else self.centrum.page.oferty
            signature = (id(offers), id(d))
            if signature != self._lista_id:
                selected = {i.row() for i in self.lista.selectedIndexes()}
                self.lista.clearContents()
                self.lista.setRowCount(len(offers))
                current = self.produkt.currentIndex()
                self.produkt.clear()
                for i, o in enumerate(offers):
                    self.produkt.addItem(o.sku + " • " + o.tytul, i)
                    self.lista.setItem(i, 0, QTableWidgetItem(o.sku))
                    self.lista.setItem(i, 1, QTableWidgetItem(o.tytul))
                    if i in selected:
                        self.lista.selectionModel().select(
                            self.lista.model().index(i, 0),
                            QItemSelectionModel.SelectionFlag.Select
                            | QItemSelectionModel.SelectionFlag.Rows,
                        )
                self.produkt.setCurrentIndex(max(0, current))
                self._lista_id = signature
            for i, offer in enumerate(offers):
                settings = d._ustawienia(i) if d else None
                price = (
                    f"{settings.cena or offer.cena} {settings.waluta}"
                    if settings
                    else str(offer.cena)
                )
                quantity = str(settings.ilosc) if settings else "—"
                status, _ = self.centrum.odznaka_wiersza(i)
                metadata = d._dane_edycji(i) if d else None
                category = (
                    settings.kategoria
                    if settings and settings.nowy
                    else metadata.produkt.kategoria
                    if metadata
                    else "—"
                )
                for col, value in ((2, price), (3, quantity), (4, status), (6, category)):
                    item = self.lista.item(i, col)
                    if item is None:
                        self.lista.setItem(i, col, QTableWidgetItem(value))
                    elif item.text() != value:
                        item.setText(value)
                category_item = self.lista.item(i, 6)
                if category_item is not None:
                    category_item.setToolTip(
                        d.nazwy_kategorii.get(category, category) if d else category
                    )
                row_state = self.centrum._stan_wiersza(i, d)
                details = list(row_state.problemy)
                if d and i < len(d.wyniki) and d.wyniki[i].komunikat:
                    details.append(d.wyniki[i].komunikat)
                status_item = self.lista.item(i, 4)
                if status_item is not None:
                    status_item.setToolTip("\n".join(dict.fromkeys(details)) or status)
            self._miniatury_listy()
            self.lista.viewport().update()
            rows = self.wiersze()
            busy = bool(d and (d.trwa or d.nieaktualny))
            editable = bool(d) and not busy
            self.wstrzymaj.setVisible(bool(d and d.trwa))
            self.wstrzymaj.setEnabled(bool(d and d.anuluj.isEnabled()))
            self.produkt.setVisible(self.zakres.currentIndex() == 2)
            self.opis_zakresu.setText(f"{len(rows)} z {len(offers)} produktów")
            self.zakres.setEnabled(not busy)
            self.produkt.setEnabled(not busy)
            self.lista.setEnabled(not busy)
            self.zapisz.setEnabled(editable)
            self.przywroc.setEnabled(
                editable
                and (self.punkt is not None or (d is not None and d.wznowienie is not None))
            )
            self.zapisz.setText(
                "Zapisz roboczo"
                if d is not None and d.wznowienie is not None
                else "Zapisz roboczo (sesja)"
            )
            self.aktywne["start"].setVisible(d is None)
            for key, button in self.aktywne.items():
                button.setEnabled(bool(rows) and not busy)
                if key == "import":
                    button.setEnabled(self.centrum.page.wczytaj_paczke.isEnabled())
                elif key in {"produkt", "parametr_jeden"}:
                    button.setEnabled(not busy and len(rows) == 1)
                elif key == "aktualizuj":
                    button.setEnabled(
                        bool(rows)
                        and not busy
                        and d is not None
                        and d.aktualizacja_paczki is not None
                    )
            for control in (
                self.waluta,
                self.ilosc,
                self.producent,
                self.lokalnie,
                self.automatycznie,
                self.kompletne,
            ):
                control.setEnabled(editable)
            if d is None:
                for i, button in enumerate(self.kroki):
                    self._oznacz_krok(button, f"{i + 1}. {KROKI[i][0]}\nOczekiwanie", False)
                self.waluta.setCurrentIndex(-1)
                self.producent.clear()
                self.licznik.setText(f"{len(offers)} produktów • rozpocznij przygotowanie Allegro")
                self.wynik.setText(
                    "Wczytaj paczkę i połącz konto. Następnie możesz otworzyć dowolny krok."
                )
                self.aktywne["wyslij"].setEnabled(False)
                return
            for source, target in ((d.waluta, self.waluta), (d.producent_lokalny, self.producent)):
                if [source.itemText(i) for i in range(source.count())] != [
                    target.itemText(i) for i in range(target.count())
                ]:
                    target.clear()
                    for i in range(source.count()):
                        target.addItem(source.itemText(i), source.itemData(i))
                if target.isEditable():
                    target.setEditText(source.currentText())
                else:
                    target.setCurrentIndex(source.currentIndex())
            self.producent.setEnabled(editable and d.producent_lokalny.isEnabled())
            self.lokalnie.setEnabled(editable and d.katalog_uzytkownika is not None)
            self.ilosc.setValue(d.ilosc.value())
            for check_source, check_target in (
                (d.zapis_lokalny, self.lokalnie),
                (d.automatyczny_dobor, self.automatycznie),
                (d.kompletny, self.kompletne),
            ):
                check_target.setChecked(check_source.isChecked())
            if d.info.text() != self._info_dialogu:
                self._info_dialogu = d.info.text()
                self.komunikat.setText(self._info_dialogu)
                self.komunikat.setToolTip(self._info_dialogu)
            states = postep(d, rows)
            for i, (button, (text, complete)) in enumerate(zip(self.kroki, states, strict=True)):
                status = (
                    "✓ Uzupełnione"
                    if complete
                    else "Opcjonalne"
                    if i == 5 or (i in {3, 4} and not d.kompletny.isChecked())
                    else "Do sprawdzenia"
                    if i in {1, 2, 6}
                    else "Wymaga uwagi"
                )
                self._oznacz_krok(button, f"{i + 1}. {KROKI[i][0]}\n{status}", complete)
                button.setToolTip(text)
            self.opis_kroku.setText(KROKI[self.krok][1] + " Stan: " + states[self.krok][0])
            self.licznik.setText(
                f"Postęp ustawień: {sum(done for _, done in states)}/{len(states)} • "
                + (
                    f"Operacja: {d.pasek.value()}/{d.pasek.maximum()}"
                    if d.trwa
                    else "Sesja nieaktualna"
                    if d.nieaktualny
                    else "Dane robocze"
                )
            )
            ready = sum(d._mozna_wyslac(i) for i in rows)
            channels = "Allegro"
            if d.kanaly:
                channels = (
                    " + ".join(
                        name
                        for check, name in (
                            (d.kanaly.allegro, "Allegro"),
                            (d.kanaly.presta, "PrestaShop"),
                        )
                        if check.isChecked()
                    )
                    or "brak wybranego kanału"
                )
            self.wynik.setText(
                f"Kanały: {channels}. Gotowe szkice Allegro: {ready}/{len(rows)}. "
                + (d.info.text() or "Sprawdź paczkę przed wysyłką.")
            )
            self.aktywne["wyslij"].setEnabled(
                editable and bool(ready) and d.utworz_przycisk.isEnabled()
            )
            for key, action_target in (
                ("sprawdz", d.sprawdz_przycisk),
                ("podglad", d.podglad_wysylki_przycisk),
            ):
                self.aktywne[key].setEnabled(editable and bool(rows) and action_target.isEnabled())
            self.aktywne["wyniki"].setEnabled(editable and d.wynik_przycisk.isEnabled())
            allegro = d.kanaly is None or (
                d.kanaly.allegro.isChecked() and not d.kanaly.presta.isChecked()
            )
            self.aktywne["proba"].setEnabled(editable and allegro and bool(ready))
            self.aktywne["po_probie"].setEnabled(editable and allegro and bool(d._proba_indeksy))
            self.aktywne["popraw_bledne"].setEnabled(
                editable
                and any(
                    w.stan in {"Odrzucono", "Do poprawy"} and d._edytowalny(i)
                    for i, w in enumerate(d.wyniki)
                )
            )
            self.aktywne["ponow_poprawione"].setEnabled(
                editable and any(d._mozna_wyslac(i) for i in d._odrzucenia)
            )
            summary_id = (
                id(d.oferty),
                id(d.plany),
                id(d.wyniki),
                rows,
                d.trwa,
                d._wysylany_indeks,
                frozenset(d._zmienione),
                tuple(d._ustawienia(i) for i in rows),
            )
            if summary_id != self._podsumowanie_id:
                self.tabela.setRowCount(len(rows))
                for row, i in enumerate(rows):
                    u = d._ustawienia(i)
                    plan = d.plany[i] if i < len(d.plany) else None
                    result = d.wyniki[i] if i < len(d.wyniki) else None
                    state = (
                        "W trakcie — czekamy na odpowiedź Allegro"
                        if d.trwa and d._wysylany_indeks == i
                        else result.stan + ": " + result.komunikat
                        if result
                        else " • ".join(plan.bledy)
                        if plan and plan.bledy
                        else "Gotowe do szkicu"
                        if d._mozna_wyslac(i)
                        else "Do sprawdzenia"
                    )
                    for col, value in enumerate(
                        (
                            d.oferty[i].sku,
                            f"{u.cena or d.oferty[i].cena} {u.waluta} × {u.ilosc}",
                            state,
                        )
                    ):
                        item = QTableWidgetItem(value)
                        item.setToolTip(value)
                        self.tabela.setItem(row, col, item)
                self._podsumowanie_id = summary_id
        finally:
            self._synchronizacja = False

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if not hasattr(self, "kroki"):
            return
        columns = 7 if self.width() >= 1050 else 4 if self.width() >= 700 else 2
        for i, button in enumerate(self.kroki):
            self.kroki_grid.addWidget(button, i // columns, i % columns)
        for col in range(7):
            self.kroki_grid.setColumnStretch(col, 1 if col < columns else 0)
        if hasattr(self, "footer"):
            footer_cols = 5 if self.width() >= 1050 else 3
            for i, button in enumerate(
                (self.wstecz, self.zapisz, self.przywroc, self.zaawansowane, self.dalej)
            ):
                self.footer.addWidget(button, i // footer_cols, i % footer_cols)
            for col in range(5):
                self.footer.setColumnStretch(col, 1 if col < footer_cols else 0)
        compact = self.height() < 700
        if compact != self._zwarty:
            self._zwarty = compact
            self.root.setContentsMargins(
                12 if compact else 16,
                8 if compact else 14,
                12 if compact else 16,
                8 if compact else 14,
            )
            self.root.setSpacing(6 if compact else 10)
            for frames in self.karty:
                for frame in frames:
                    box = frame.layout()
                    if box is not None:
                        box.setContentsMargins(
                            12 if compact else 20,
                            10 if compact else 20,
                            12 if compact else 20,
                            10 if compact else 20,
                        )
                        box.setSpacing(8 if compact else 12)
            self._motyw()
        cols = 2 if self.width() >= 1000 else 1
        for grid, cards in zip(self.grids, self.karty, strict=True):
            step = self.grids.index(grid)
            for i, card in enumerate(cards):
                content_height = step not in {0, 6} or i == 0
                grid.addWidget(
                    card,
                    i // cols,
                    i % cols,
                    Qt.AlignmentFlag.AlignTop if content_height else Qt.AlignmentFlag(0),
                )
            split = cols == 2 and len(cards) > 1
            grid.setColumnStretch(0, 3 if split and step == 0 else 4 if split and step == 6 else 1)
            grid.setColumnStretch(
                1, 7 if split and step == 0 else 6 if split and step == 6 else 1 if split else 0
            )

    def _motyw(self) -> None:
        if self._styl_w_trakcie:
            return
        self._styl_w_trakcie = True
        try:
            dark = ciemny_motyw_aplikacji()
            bg, panel, text, muted, line = (
                ("#070B14", "#121A2B", "#EDF2FA", "#AEBBD0", "#263247")
                if dark
                else ("#F1F4F9", "#FFFFFF", "#17263A", "#52637C", "#D9E1ED")
            )
            padding = 5 if self._zwarty else 8
            css = f"""
QWidget#konfiguratorPaczki {{background:{bg};color:{text};}}
QWidget#konfiguratorPaczki QWidget {{font-family:'Inter Variable';}}
QWidget#konfiguratorPaczki QLabel {{color:{text};background:transparent;font-size:13px;}}
QWidget#konfiguratorPaczki QLabel#tytulKonfiguratora {{font-size:23px;font-weight:600;}}
QWidget#konfiguratorPaczki QLabel#naglowekKonfiguratora,
QWidget#konfiguratorPaczki QLabel#tytulKartyKonfiguracji {{font-size:16px;font-weight:600;}}
QWidget#konfiguratorPaczki QLabel#opisKonfiguratora {{color:{muted};font-size:12px;}}
QWidget#konfiguratorPaczki QFrame#kartaKonfiguracji {{
background:{panel};border:1px solid {line};border-radius:14px;
}}
QWidget#konfiguratorPaczki QPushButton,
QWidget#konfiguratorPaczki QComboBox,
QWidget#konfiguratorPaczki QSpinBox {{
background:{panel};color:{text};border:1px solid {line};border-radius:9px;
padding:{padding}px;min-height:18px;
}}
QWidget#konfiguratorPaczki QPushButton:hover,
QWidget#konfiguratorPaczki QPushButton:focus {{border-color:#3B82F6;}}
QWidget#konfiguratorPaczki QPushButton#krokKonfiguratora {{font-size:12px;padding:7px;}}
QWidget#konfiguratorPaczki QPushButton[gotowy="true"] {{color:#60A5FA;}}
QWidget#konfiguratorPaczki QPushButton:checked {{
background:#17365A;border-color:#3B82F6;color:#60A5FA;
}}
QWidget#konfiguratorPaczki QPushButton#primaryKonfiguratora {{
background:#2563EB;color:white;font-weight:600;
}}
QWidget#konfiguratorPaczki QPushButton:disabled {{color:{muted};}}
QWidget#konfiguratorPaczki QCheckBox {{color:{text};spacing:8px;}}
QWidget#konfiguratorPaczki QCheckBox:disabled {{color:{muted};}}
QWidget#konfiguratorPaczki QLineEdit {{
background:{panel};color:{text};selection-background-color:#2563EB;
}}
QWidget#konfiguratorPaczki QTableWidget {{background:{bg};color:{text};border:0;}}
QWidget#konfiguratorPaczki QHeaderView::section {{
background:{panel};color:{muted};border:0;padding:8px;
}}
QWidget#konfiguratorPaczki QScrollArea {{border:0;background:{bg};}}
QWidget#konfiguratorPaczki QScrollArea > QWidget > QWidget {{background:{bg};}}
"""
            if self.styleSheet() != css:
                self.setStyleSheet(css)
        finally:
            self._styl_w_trakcie = False

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange and hasattr(self, "kroki"):
            QTimer.singleShot(0, self, self._motyw)
