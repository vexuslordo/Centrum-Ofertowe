"""Jedno okno GPSR/dostawy/warunków dla wskazanej grupy ofert."""

from collections.abc import Callable
from typing import cast

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from shiboken6 import isValid

from vexlab.gui.producenci import Uruchom
from vexlab.gui.szablony_ofert import WyborSzablonu
from vexlab.gui.tekst_podgladu import etykieta
from vexlab.gui.uklad_konfiguracji_sprzedazy import (
    ParaPolGPSR,
    PolaGPSR,
    SkrotyBezpieczenstwa,
    WidokKonfiguracjiSprzedazy,
    ikona_konfiguracji,
    karta,
    napis,
)
from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.szablony_ofert import SzablonyOfert
from vexlab.przypadki_uzycia.ustawienia_sprzedazy_allegro import (
    CZASY,
    WOJEWODZTWA,
    SlownikiSprzedazy,
    UstawieniaSprzedazy,
    WyborSprzedazy,
    bledy_pol_ustawien,
    sprawdz_slowniki,
    wlasna_lokalizacja,
)


class DaneSprzedazyAllegro(QDialog):
    def __init__(
        self,
        parent: QWidget,
        slowniki: SlownikiSprzedazy,
        ustawienia: UstawieniaSprzedazy | None,
        liczba: int,
        pobierz: Callable[[], SlownikiSprzedazy] | None = None,
        uruchom: Uruchom | None = None,
        aktualne: Callable[[], bool] | None = None,
        szablony_ofert: SzablonyOfert | None = None,
        zapisz_roboczo: Callable[[UstawieniaSprzedazy], None] | None = None,
        odnow_polaczenie: Callable[[Callable[[], None], Callable[[str, str], None]], None]
        | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        self.setSizeGripEnabled(True)
        self.wynik: UstawieniaSprzedazy | None = None
        self._pobierz, self._uruchom, self._aktualne = pobierz, uruchom, aktualne
        self._odnow_polaczenie = odnow_polaczenie
        self._zamkniete = self._laduje = False
        self._mozna_zapisac = pobierz is None
        self._slowniki = slowniki
        self._liczba = liczba
        self._pokaz_bledy = False
        self._zapisz_roboczo = zapisz_roboczo
        self.roboczy_wynik: UstawieniaSprzedazy | None = None
        self.finished.connect(self._zakoncz)

        u = ustawienia or UstawieniaSprzedazy()
        self.setWindowTitle(f"GPSR, dostawa i warunki • {liczba} ofert")
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        self.widok = WidokKonfiguracjiSprzedazy(self, liczba)
        root.addWidget(self.widok)
        layout = self.widok.stopka
        self.status = self.widok.status
        self.status.setText(
            "Pobieranie ustawień konta Allegro…" if pobierz else "Listy ustawień gotowe."
        )
        self.odswiez = self.widok.odswiez
        self.odswiez.hide()
        self.widok.odswiez_panel.setEnabled(pobierz is not None)
        self.status.setVisible(pobierz is not None)
        self.odswiez.clicked.connect(self.pobierz_listy)
        self.postep = self.widok.postep
        self._sekcje: list[QLabel] = []
        self.tabs = self.widok.tabs
        self.widok.krok_wybrany.connect(self.tabs.setCurrentIndex)
        self.widok.pole_wybrane.connect(self._skocz_do_pola)

        def page(nazwa: str) -> QFormLayout:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            host = QFrame()
            host.setObjectName("kartaKonfiguracji")
            host.setMinimumWidth(0)
            form = QFormLayout(host)
            form.setContentsMargins(20, 20, 20, 20)
            form.setVerticalSpacing(12)
            form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
            form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
            title = ("Informacje GPSR", "Dostawa", "Warunki sprzedaży")[self.tabs.count()]
            form.addRow(napis(title, "tytulKartyKonfiguracji"))
            scroll.setWidget(host)
            self.tabs.addTab(scroll, nazwa)
            summary = etykieta("")
            summary.setAccessibleName("Stan sekcji " + nazwa)
            form.addRow(summary)
            summary.hide()  # Pełne powody są przy polach; stan podsumowuje lewy panel.
            self._sekcje.append(summary)
            return form

        def wybor(
            nazwa: str,
            rows: tuple[WyborSprzedazy, ...],
            current: str,
            wyjatek: tuple[str, str] | None = None,
        ) -> QComboBox:
            box = QComboBox()
            box.setAccessibleName(nazwa)
            box.setMinimumContentsLength(8)
            box.setMinimumWidth(0)
            box.setSizeAdjustPolicy(
                QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
            )
            box.addItem("Wybierz: " + nazwa.lower() + "…", "")
            if wyjatek:
                box.addItem(*wyjatek)
            for w in rows:
                box.addItem(w.nazwa + (" • " + w.opis if w.opis else ""), w.id)
                box.setItemData(box.count() - 1, w.opis, 3)
            box.setCurrentIndex(max(0, box.findData(current)))
            return box

        gpsr = page("1. GPSR")
        self.producent = wybor("Producent GPSR", slowniki.producenci, u.producent)
        self.osoba = wybor(
            "Osoba odpowiedzialna w UE",
            slowniki.osoby,
            u.osoba,
            ("Nie dotyczy — producent nie wymaga dodatkowej osoby", "nie_dotyczy"),
        )
        podmioty_gpsr = ParaPolGPSR(self.producent, self.osoba)
        safety, safety_box = karta("Szablony bezpieczeństwa")
        self.bezpieczenstwo = QPlainTextEdit(u.bezpieczenstwo)
        self.bezpieczenstwo.setAccessibleName("Informacje o bezpieczeństwie produktu")
        self.bezpieczenstwo.setPlaceholderText("Wprowadź instrukcje bezpieczeństwa dla produktu…")
        self.bezpieczenstwo.setMinimumHeight(220)
        self.bezpieczenstwo.setMaximumHeight(260)
        self.szablony: WyborSzablonu | None = None
        if szablony_ofert is not None:
            self.szablony = WyborSzablonu(
                self,
                szablony_ofert,
                "bezpieczenstwo",
                self.bezpieczenstwo.toPlainText,
                self.bezpieczenstwo.setPlainText,
                pionowo=True,
            )
            self.szablony.wybor.setItemText(0, "Wczytaj zapisany szablon…")
            self.szablony.zapis.setText("Zapisz jako nowy")
            self.szablony.usuniecie.setText("Usuń szablon")
            safety_box.addWidget(self.szablony)
        else:
            safety_box.addWidget(
                napis("Własne szablony nie są dostępne w tym oknie.", "opisKonfiguracji")
            )
        safety_box.addWidget(
            napis("Ostrzeżenia i instrukcje bezpieczeństwa *", "etykietaPolaKonfiguracji")
        )
        self.skroty = SkrotyBezpieczenstwa()
        self.skroty.wstaw.connect(self._wstaw_fragment)
        safety_box.addWidget(self.skroty)
        safety_box.addWidget(self.bezpieczenstwo)
        self.licznik_znakow = napis("0 / 5000 znaków", "opisKonfiguracji")
        self.licznik_znakow.setAlignment(Qt.AlignmentFlag.AlignRight)
        safety_box.addWidget(self.licznik_znakow)
        self.stan_gpsr = napis("", "statusKonfiguracji")
        safety_box.addWidget(self.stan_gpsr)
        safety_box.addWidget(
            napis(
                "Wskazówka: opisz zagrożenia i zasady bezpiecznego użytkowania zgodnie "
                "z dokumentacją produktu. Szybkie wstawki są przykładowymi "
                "fragmentami do dostosowania.",
                "opisKonfiguracji",
            )
        )
        gpsr.addRow(PolaGPSR(podmioty_gpsr, safety))
        dostawa = page("2. Dostawa")
        self.dostawa = wybor("Cennik dostaw", slowniki.dostawy, u.dostawa)
        dostawa.addRow("Cennik dostaw *", self.dostawa)
        times = tuple(
            WyborSprzedazy(v, label)
            for v, label in zip(
                CZASY,
                (
                    "Natychmiast",
                    "24 godziny",
                    "2 dni",
                    "3 dni",
                    "4 dni",
                    "5 dni",
                    "7 dni",
                    "10 dni",
                    "14 dni",
                    "21 dni",
                    "30 dni",
                    "60 dni",
                ),
                strict=True,
            )
        )
        self.czas = wybor("Czas wysyłki", times, u.czas)
        dostawa.addRow("Czas wysyłki *", self.czas)
        dostawa.addRow(etykieta("Lokalizacja nadania domyślnie pochodzi z konta Allegro."))
        self.inna_lokalizacja = QCheckBox("Podaj inną lokalizację (opcjonalnie)")
        self.inna_lokalizacja.setChecked(wlasna_lokalizacja(u))
        dostawa.addRow(self.inna_lokalizacja)
        self.kraj = QLineEdit(u.kraj)
        self.kraj.setMaxLength(2)
        self.kraj.setPlaceholderText("np. PL")
        self.miasto = QLineEdit(u.miasto)
        self.miasto.setMaxLength(50)
        self.kod = QLineEdit(u.kod)
        self.kod.setMaxLength(12)
        self.wojewodztwo = wybor(
            "Województwo nadania",
            tuple(WyborSprzedazy(v, v.replace("_", " ").title()) for v in WOJEWODZTWA),
            u.wojewodztwo,
        )
        pola_lokalizacji = (
            ("Kraj nadania *", self.kraj),
            ("Miejscowość *", self.miasto),
            ("Kod pocztowy *", self.kod),
            ("Województwo (Polska) *", self.wojewodztwo),
        )
        for label, widget in pola_lokalizacji:
            widget.setAccessibleName(label)
            dostawa.addRow(label, widget)
            dostawa.setRowVisible(widget, self.inna_lokalizacja.isChecked())
        self.inna_lokalizacja.toggled.connect(
            lambda visible: [
                dostawa.setRowVisible(widget, visible) for _, widget in pola_lokalizacji
            ]
        )
        warunki = page("3. Warunki sprzedaży")
        self.zwroty = wybor("Warunki zwrotów", slowniki.zwroty, u.zwroty)
        self.reklamacje = wybor("Warunki reklamacji", slowniki.reklamacje, u.reklamacje)
        self.gwarancja = wybor(
            "Gwarancja", slowniki.gwarancje, u.gwarancja, ("Brak dodatkowej gwarancji", "brak")
        )
        self.faktura = wybor(
            "Rodzaj faktury",
            tuple(
                WyborSprzedazy(v, label)
                for v, label in (
                    ("VAT", "Faktura VAT"),
                    ("VAT_MARGIN", "Faktura VAT marża"),
                    ("WITHOUT_VAT", "Faktura bez VAT"),
                    ("NO_INVOICE", "Nie wystawiam faktury"),
                )
            ),
            u.faktura,
        )
        for label, widget in (
            ("Zwroty *", self.zwroty),
            ("Reklamacje *", self.reklamacje),
            ("Gwarancja *", self.gwarancja),
            ("Faktura *", self.faktura),
        ):
            warunki.addRow(label, widget)
        self.info = etykieta("Zmiany oczekują zastosowania. Oferty nie zostaną teraz wysłane.")
        layout.addWidget(self.info)
        self.nawigacja = QHBoxLayout()
        self.anuluj = QPushButton("Anuluj")
        self.anuluj.clicked.connect(self.reject)
        self.nawigacja.addWidget(self.anuluj)
        self.nawigacja.addStretch()
        self.roboczo = QPushButton("Zapisz roboczo")
        self.roboczo.setEnabled(self._mozna_zapisac)
        self.roboczo.setToolTip(
            "Zachowuje uzupełnienie w tej sesji dla wybranych ofert. Nie stosuje zmian w paczce."
        )
        self.roboczo.clicked.connect(self._zapisz_szkic)
        self.nawigacja.addWidget(self.roboczo)
        self.wstecz = QPushButton("Wstecz")
        self.dalej = QPushButton("Dalej: Dostawa")
        self.dalej.setObjectName("primary")
        self.dalej.setMinimumHeight(44)
        self.nawigacja.addWidget(self.wstecz)
        self.nawigacja.addWidget(self.dalej)
        self.wstecz.clicked.connect(lambda: self.tabs.setCurrentIndex(self.tabs.currentIndex() - 1))
        self.dalej.clicked.connect(self._nastepna_sekcja)
        self.tabs.currentChanged.connect(self._nawiguj)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save)
        buttons.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        self.buttons_zastosuj = buttons
        self.zastosuj = buttons.button(QDialogButtonBox.StandardButton.Save)
        self.zastosuj.setText(f"Zastosuj do {liczba} ofert")
        self.zastosuj.setObjectName("primary")
        self.zastosuj.setMinimumHeight(44)
        self.zastosuj.setEnabled(self._mozna_zapisac)
        self.nawigacja.addWidget(buttons)
        for button, symbol in (
            (self.anuluj, "x"),
            (self.roboczo, "save"),
            (self.wstecz, "arrow-left"),
            (self.dalej, "arrow-right"),
            (self.zastosuj, "circle-check"),
        ):
            button.setIcon(ikona_konfiguracji(symbol))
        if self.szablony is not None:
            self.szablony.zapis.setIcon(ikona_konfiguracji("save"))
            self.szablony.usuniecie.setIcon(ikona_konfiguracji("trash-2", "#EF4444"))
        layout.addLayout(self.nawigacja)
        self._oczekiwane = {
            key: getattr(u, attr)
            for key, attr in (
                ("producenci", "producent"),
                ("osoby", "osoba"),
                ("dostawy", "dostawa"),
                ("zwroty", "zwroty"),
                ("reklamacje", "reklamacje"),
                ("gwarancje", "gwarancja"),
            )
        }
        if pobierz is not None:
            QTimer.singleShot(0, self, self.pobierz_listy)
        buttons.accepted.connect(self.zapisz)
        buttons.rejected.connect(self.reject)
        self._grupy = (
            ("producent", "osoba", "bezpieczenstwo"),
            ("dostawa", "czas", "kraj", "miasto", "kod", "wojewodztwo"),
            ("zwroty", "reklamacje", "gwarancja", "faktura"),
        )
        for names in self._grupy:
            for name in names:
                widget = getattr(self, name)
                if isinstance(widget, QComboBox):
                    widget.currentIndexChanged.connect(self._odswiez_gotowosc)
                else:
                    widget.textChanged.connect(self._odswiez_gotowosc)
        self.inna_lokalizacja.toggled.connect(self._odswiez_gotowosc)
        for button in self.findChildren(QPushButton):
            button.setAutoDefault(False)
        self._odswiez_gotowosc()
        self._nawiguj()
        # Samo resize przed zbudowaniem layoutu nie chroni dialogu przed
        # ściśnięciem przez Qt/menedżer okien. Minimum jest w jednostkach
        # logicznych i mieści się również na mniejszym ekranie przy dużym DPI.
        ekran = self.screen().availableGeometry()
        szerokosc = max(1, ekran.width() - 48)
        wysokosc = max(1, ekran.height() - 80)
        self.setMinimumSize(min(720, szerokosc), min(560, wysokosc))
        self.resize(ekran.size())
        self.setWindowState(self.windowState() | Qt.WindowState.WindowMaximized)

    def _zakoncz(self, _wynik: int) -> None:
        self._zamkniete = True

    def pobierz_listy(self, po_odnowieniu: bool = False) -> None:
        if self._zamkniete or self._laduje or self._pobierz is None or self._uruchom is None:
            return
        self._laduje = True
        self._mozna_zapisac = False
        self.zastosuj.setEnabled(False)
        self.odswiez.setEnabled(False)
        self.widok.odswiez_panel.setEnabled(False)
        self.roboczo.setEnabled(False)
        self.status.show()
        self.status.setText("Pobieranie ustawień konta Allegro…")

        def zywe() -> bool:
            if not isValid(self) or self._zamkniete:
                return False
            if self._aktualne is not None and not self._aktualne():
                self._laduje = False
                self.status.setText(
                    "Sesja konta zmieniła się. Zamknij formularz i otwórz go ponownie."
                )
                return False
            return True

        def sukces(w: object) -> None:
            if not zywe():
                return
            result = cast(SlownikiSprzedazy, w)
            self._laduje = False
            self._slowniki = result
            groups = (
                ("producenci", self.producent, "Producenci GPSR", None),
                (
                    "osoby",
                    self.osoba,
                    "Osoby odpowiedzialne",
                    ("Nie dotyczy — producent nie wymaga dodatkowej osoby", "nie_dotyczy"),
                ),
                ("dostawy", self.dostawa, "Cenniki dostaw", None),
                ("zwroty", self.zwroty, "Zwroty", None),
                ("reklamacje", self.reklamacje, "Reklamacje", None),
                ("gwarancje", self.gwarancja, "Gwarancje", ("Brak dodatkowej gwarancji", "brak")),
            )
            messages = []
            errors: dict[str, list[str]] = {}
            for key, box, label, special in groups:
                ident = str(box.currentData() or self._oczekiwane.get(key, ""))
                box.clear()
                box.addItem("Wybierz…", "")
                if special:
                    box.addItem(*special)
                rows = getattr(result, key)
                for value in rows:
                    box.addItem(value.nazwa + (" • " + value.opis if value.opis else ""), value.id)
                box.setCurrentIndex(max(0, box.findData(ident)))
                error = dict(result.bledy).get(key)
                if error:
                    errors.setdefault(error, []).append(label)
                elif not rows:
                    messages.append(label + ": brak zapisanych pozycji na koncie Allegro.")
                if not error:
                    self._oczekiwane.pop(key, None)
            messages = [
                ", ".join(labels) + ": " + error for error, labels in errors.items()
            ] + messages
            self._mozna_zapisac = True
            self._odswiez_gotowosc()
            self.zastosuj.setEnabled(True)
            self.odswiez.setEnabled(True)
            self.widok.odswiez_panel.setEnabled(True)
            self.roboczo.setEnabled(True)
            self.status.setText("\n".join(messages) if messages else "Dane konta pobrane.")
            self.status.setVisible(bool(messages))

        def pokaz_blad(kod: str, opis: str) -> None:
            if not zywe():
                return
            self._laduje = False
            self.odswiez.setEnabled(True)
            self.widok.odswiez_panel.setEnabled(True)
            self.roboczo.setEnabled(True)
            self.status.show()
            self.status.setText("Nie pobrano ustawień: " + opis + "\nUżyj „Pobierz dane ponownie”.")

        def blad(kod: str, opis: str) -> None:
            if not zywe():
                return
            if (
                kod in {"AUTORYZACJA", "WYGASLA"}
                and not po_odnowieniu
                and self._odnow_polaczenie is not None
            ):
                self.status.setText("Odnawianie połączenia Allegro przed pobraniem list…")

                def ponow() -> None:
                    if zywe():
                        self._laduje = False
                        self.pobierz_listy(True)

                self._odnow_polaczenie(ponow, pokaz_blad)
                return
            pokaz_blad(kod, opis)

        self._uruchom(self._pobierz, sukces, blad)

    def zapisz(self) -> None:
        if self._aktualne is not None and not self._aktualne():
            self.info.setText("Zmieniono sesję konta. Otwórz formularz ponownie.")
            self.zastosuj.setEnabled(False)
            return
        if not self._mozna_zapisac or self._laduje:
            self.info.setText(
                "Najpierw pobierz listy ustawień konta. Wpisane dane pozostają w formularzu."
            )
            return
        u = self._wartosc()
        bledy = bledy_pol_ustawien(u)
        if bledy:
            self._pokaz_bledy = True
            self._odswiez_gotowosc()
            self._przejdz_do_braku()
            return
        try:
            sprawdz_slowniki(u, self._slowniki)
        except BladAllegro as exc:
            self.info.setText(str(exc))
            return
        self.wynik = u
        self.accept()

    def _wartosc(self) -> UstawieniaSprzedazy:
        return UstawieniaSprzedazy(
            str(self.producent.currentData()),
            str(self.osoba.currentData()),
            self.bezpieczenstwo.toPlainText().strip(),
            str(self.dostawa.currentData()),
            str(self.czas.currentData()),
            str(self.zwroty.currentData()),
            str(self.reklamacje.currentData()),
            str(self.gwarancja.currentData()),
            self.kraj.text().strip().upper() if self.inna_lokalizacja.isChecked() else "",
            self.miasto.text().strip() if self.inna_lokalizacja.isChecked() else "",
            self.kod.text().strip() if self.inna_lokalizacja.isChecked() else "",
            str(self.wojewodztwo.currentData()) if self.inna_lokalizacja.isChecked() else "",
            str(self.faktura.currentData()),
        )

    def _nawiguj(self) -> None:
        index = self.tabs.currentIndex()
        self.wstecz.setEnabled(index > 0)
        self.dalej.setVisible(index < 2)
        self.buttons_zastosuj.setVisible(index == 2)
        self.zastosuj.setVisible(index == 2)
        self.dalej.setText(
            ("Dalej: Dostawa", "Dalej: Warunki sprzedaży", "Sprawdź uzupełnienie")[index]
        )
        if hasattr(self, "_grupy"):
            self._odswiez_gotowosc()

    def _nastepna_sekcja(self) -> None:
        index = self.tabs.currentIndex()
        errors = dict(bledy_pol_ustawien(self._wartosc()))
        missing = [name for name in self._grupy[index] if name in errors]
        if missing:
            self._pokaz_bledy = True
            self._odswiez_gotowosc()
            self._skocz_do_pola(missing[0])
            self.info.setText(errors[missing[0]] + " Pozostałe wartości zachowano.")
        elif index < 2:
            self.tabs.setCurrentIndex(index + 1)
        else:
            self.zapisz()

    def _skocz_do_pola(self, name: str) -> None:
        if name == "gotowe":
            self._pokaz_bledy = True
            self._odswiez_gotowosc()
            if bledy_pol_ustawien(self._wartosc()):
                self._przejdz_do_braku()
            else:
                self.tabs.setCurrentIndex(2)
                self.zastosuj.setFocus()
            return
        index = (
            1
            if name == "inna_lokalizacja"
            else next((i for i, group in enumerate(self._grupy) if name in group), 0)
        )
        self.tabs.setCurrentIndex(index)
        widget = getattr(self, name)
        self.widok.oznacz_pole(name)
        widget.setFocus()
        scroll = cast(QScrollArea, self.tabs.widget(index))
        scroll.ensureWidgetVisible(widget)

    def _zapisz_szkic(self) -> None:
        if self._laduje or self._zamkniete:
            return
        if self._aktualne is not None and not self._aktualne():
            self.info.setText("Zmieniono sesję. Otwórz formularz ponownie.")
            return
        self.roboczy_wynik = self._wartosc()
        if self._zapisz_roboczo is not None:
            self._zapisz_roboczo(self.roboczy_wynik)
        self.info.setText(
            "✓ Zapisano roboczo w tej sesji. Zastosuj na końcu, aby zatwierdzić ustawienia ofert."
        )

    def _wstaw_fragment(self, name: str) -> None:
        fragments = {
            "Ostrzeżenie": (
                "Przed użyciem zapoznaj się z ostrzeżeniami producenta oraz "
                "przeznaczeniem produktu."
            ),
            "Instrukcja": (
                "Używaj produktu zgodnie z instrukcją producenta. Zachowaj instrukcję "
                "do późniejszego wykorzystania."
            ),
            "Dzieci": (
                "Jeżeli produkt nie jest przeznaczony dla dzieci: przechowuj go oraz "
                "opakowanie poza ich zasięgiem."
            ),
            "Bateria": (
                "Jeżeli produkt zawiera baterię lub akumulator: stosuj zasady "
                "ładowania, wymiany i utylizacji wskazane przez producenta. Nie używaj "
                "uszkodzonych ogniw."
            ),
            "Chemikalia": (
                "Jeżeli produkt zawiera substancje chemiczne: stosuj ostrzeżenia z "
                "etykiety i karty charakterystyki. Przechowuj zgodnie z zaleceniami "
                "producenta."
            ),
        }
        value = fragments[name]
        cursor = self.bezpieczenstwo.textCursor()
        prefix = "\n\n" if cursor.position() else ""
        if (
            len(self.bezpieczenstwo.toPlainText())
            - len(cursor.selectedText())
            + len(prefix + value)
            > 5000
        ):
            self.info.setText(
                "Fragment nie mieści się w limicie 5000 znaków. Obecny tekst zachowano."
            )
            return
        cursor.beginEditBlock()
        cursor.insertText(prefix + value)
        cursor.endEditBlock()
        self.bezpieczenstwo.setTextCursor(cursor)
        self.bezpieczenstwo.setFocus()

    def _przejdz_do_braku(self) -> None:
        errors = dict(bledy_pol_ustawien(self._wartosc()))
        for index, names in enumerate(self._grupy):
            for name in names:
                if name in errors:
                    self.tabs.setCurrentIndex(index)
                    widget = getattr(self, name)
                    widget.setFocus()
                    scroll = cast(QScrollArea, self.tabs.widget(index))
                    scroll.ensureWidgetVisible(widget)
                    self.info.setText(errors[name] + " Pozostałe wartości zachowano.")
                    return

    def _odswiez_gotowosc(self) -> None:
        errors = dict(bledy_pol_ustawien(self._wartosc()))
        ready = 0
        for index, names in enumerate(self._grupy):
            missing = [errors[name] for name in names if name in errors]
            title = ("GPSR", "Dostawa", "Warunki sprzedaży")[index]
            self.tabs.setTabText(index, f"{index + 1}. {title}" + (" ✓" if not missing else ""))
            self._sekcje[index].setText(
                "Do uzupełnienia: " + " ".join(missing)
                if missing
                else "✓ Sekcja uzupełniona. Zatwierdź przyciskiem Zastosuj."
            )
            self.tabs.tabBar().setTabData(index, not missing)
            self.tabs.tabBar().update()
            self._kolor_gotowosci(self._sekcje[index], not missing)
            ready += not missing
            for name in names:
                widget = getattr(self, name)
                widget.setToolTip(errors.get(name, ""))
        self.postep.setText(f"{ready}/3 ({round(ready / 3 * 100)}%)")
        self._aktualizuj_widok(errors)
        self._kolor_gotowosci(self.postep, ready == 3)
        self._kolor_gotowosci(self.info, self._pokaz_bledy and not errors)
        if self._pokaz_bledy:
            self.info.setText(
                "Uzupełnij wskazane pola. Pozostałe wartości zachowano."
                if errors
                else "✓ Ustawienia uzupełnione. Kliknij Zastosuj, aby je zatwierdzić."
            )

    def _aktualizuj_widok(self, errors: dict[str, str]) -> None:
        ready = tuple(not any(name in errors for name in group) for group in self._grupy)
        index = self.tabs.currentIndex()
        self.widok.postep_krokow(ready, index)
        self.licznik_znakow.setText(f"{len(self.bezpieczenstwo.toPlainText())} / 5000 znaków")
        self.licznik_znakow.setProperty("bladLimitu", len(self.bezpieczenstwo.toPlainText()) > 5000)
        self.licznik_znakow.style().unpolish(self.licznik_znakow)
        self.licznik_znakow.style().polish(self.licznik_znakow)
        self.stan_gpsr.setText(
            "✓ Formularz GPSR jest kompletny"
            if ready[0]
            else errors.get("bezpieczenstwo", "Uzupełnij producenta i osobę odpowiedzialną.")
        )
        self._kolor_gotowosci(self.stan_gpsr, ready[0])
        fields = (
            (
                ("producent", "Producent GPSR"),
                ("osoba", "Osoba odpowiedzialna"),
                ("bezpieczenstwo", "Informacje bezpieczeństwa"),
            ),
            (
                ("dostawa", "Cennik dostaw"),
                ("czas", "Czas wysyłki"),
                ("inna_lokalizacja", "Lokalizacja nadania"),
            ),
            (
                ("zwroty", "Zwroty"),
                ("reklamacje", "Reklamacje"),
                ("gwarancja", "Gwarancja"),
                ("faktura", "Faktura"),
            ),
        )[index]
        values = tuple(
            (
                name,
                title,
                not any(n in errors for n in ("kraj", "miasto", "kod", "wojewodztwo"))
                if name == "inna_lokalizacja"
                else name not in errors,
            )
            for name, title in fields
        )
        self.widok.ustaw_pola(values, all(ready) and self._mozna_zapisac and not self._laduje)

    @staticmethod
    def _kolor_gotowosci(label: QLabel, gotowe: bool) -> None:
        label.setProperty("sekcjaUstawien", "gotowa" if gotowe else "")
        label.style().unpolish(label)
        label.style().polish(label)
        label.update()
