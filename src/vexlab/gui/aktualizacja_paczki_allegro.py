"""Podgląd aktualizacji istniejących ofert; brak automatycznego zapisu po ZIP."""

import json
from collections.abc import Callable
from html.parser import HTMLParser
from threading import Event
from typing import cast

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QWidget,
)

from vexlab.gui.edycja_ofert_allegro import EdycjaOfertAllegro
from vexlab.gui.podglad_oferty import ObrazyOferty, PodgladOferty
from vexlab.gui.potwierdzenie_szkicow import potwierdz_aktualizacje
from vexlab.gui.producenci import Uruchom
from vexlab.gui.ustawienia_ofert_premium import WidokUstawienOfert
from vexlab.przypadki_uzycia.aktualizacja_paczki_allegro import (
    POLA,
    AktualizujPaczkeAllegro,
    PlanAktualizacji,
)
from vexlab.przypadki_uzycia.allegro import BladAllegro, SesjaAllegro
from vexlab.przypadki_uzycia.duplikaty_allegro import IstniejacaOferta
from vexlab.przypadki_uzycia.edycja_ofert_allegro import EdytujOfertyAllegro
from vexlab.przypadki_uzycia.paczki_ofert import OfertaPodglad
from vexlab.przypadki_uzycia.podglad_zdjec import PodgladZdjec
from vexlab.przypadki_uzycia.ponowna_aktualizacja_allegro import (
    KontrolaPonownejAktualizacji,
    PonownaAktualizacjaAllegro,
)


class _TekstOpisu(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.czesc: list[str] = []

    def handle_data(self, data: str) -> None:
        self.czesc.append(data)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"p", "li", "h1", "h2", "br"}:
            self.czesc.append("\n")


def podglad_wartosci(nazwa: str, value: str) -> str:
    data = json.loads(value)
    if nazwa == "Cena" and isinstance(data, dict):
        price = data.get("price") or {}
        return f"{price.get('amount', '—')} {price.get('currency', '')}"
    if nazwa == "Ilość" and isinstance(data, dict):
        return f"{data.get('available', '—')} szt."
    if nazwa == "Zdjęcia" and isinstance(data, list):
        return f"{len(data)} zdjęć\n" + "\n".join(str(u) for u in data)
    if nazwa == "Opis" and isinstance(data, dict):
        pieces = []
        for section in data.get("sections", []):
            for item in section.get("items", []):
                if item.get("type") == "TEXT":
                    parser = _TekstOpisu()
                    parser.feed(item.get("content") or "")
                    pieces.append("".join(parser.czesc).strip())
                elif item.get("type") == "IMAGE":
                    pieces.append("Zdjęcie: " + str(item.get("url") or ""))
        return "\n\n".join(pieces) or "Brak opisu"
    return str(data) if data is not None else "Brak"


class AktualizacjaPaczkiAllegro(QDialog):
    praca_zmieniona = Signal(bool)
    postep_zmieniony = Signal(int)

    def __init__(
        self,
        parent: QWidget,
        serwis: AktualizujPaczkeAllegro,
        sesja: SesjaAllegro,
        dane: tuple[tuple[OfertaPodglad, str, int], ...],
        uruchom: Uruchom,
        aktualne: Callable[[], bool],
        zdjecia: PodgladZdjec | None = None,
        edycja: EdytujOfertyAllegro | None = None,
        tylko_opublikowane: bool = False,
    ) -> None:
        super().__init__(parent)
        self.serwis, self.sesja, self.dane = serwis, sesja, dane
        self.uruchom, self.aktualne = uruchom, aktualne
        self.edycja = edycja
        self.tylko_opublikowane = tylko_opublikowane
        self.tryb_prosty = False
        self.trwa = False
        self.stop = Event()
        self.plany: dict[int, PlanAktualizacji] = {}
        self.podglady_zapisow: dict[int, PlanAktualizacji] = {}
        self.oczekujace: dict[int, str] = {}
        self.stany_wynikow: dict[int, str] = {}
        self._odczyty = 0
        self._zamknieto = False
        self.timer_wyniku = QTimer(self)
        self.timer_wyniku.setSingleShot(True)
        self.timer_wyniku.setInterval(3000)
        self.timer_wyniku.timeout.connect(self._sprawdz_oczekujace)
        self.setWindowTitle("Aktualizuj oferty Allegro z paczki")
        view = WidokUstawienOfert(
            self,
            "Aktualizuj istniejące oferty",
            f"Konto: {sesja.konto.login} · {sesja.srodowisko.value}. "
            "Zapis zachowa ID i status publikacji.",
            f"{len(dane)} pozycji",
            panel_boczny=False,
            proporcje=(3, 2),
        )
        view.panel.hide()
        box = view.sekcja("1. Wybierz pola i dopasuj oferty")
        controls = QHBoxLayout()
        self.pola: dict[str, QCheckBox] = {}
        for key, name in POLA.items():
            checkbox = QCheckBox(name)
            checkbox.toggled.connect(self.uniewaznij)
            self.pola[key] = checkbox
            if key == "stock":
                checkbox.setToolTip(
                    "Ilość z bieżących ustawień przygotowania paczki, również indywidualna."
                )
            controls.addWidget(checkbox)
        box.addLayout(controls)
        self.dopasuj = QPushButton("Dopasuj na koncie po SKU")
        self.dopasuj.clicked.connect(self.dopasowanie)
        matching = QHBoxLayout()
        matching.addWidget(self.dopasuj, 1)
        self.kody_przycisk = QPushButton("Zmień EAN i sygnatury (SKU)…")
        self.kody_przycisk.setEnabled(edycja is not None)
        self.kody_przycisk.clicked.connect(self.edytuj_kody)
        matching.addWidget(self.kody_przycisk, 1)
        box.addLayout(matching)
        self.tabela = QTableWidget(len(dane), 4)
        self.tabela.setHorizontalHeaderLabels(
            ("SKU", "Produkt z paczki", "ID oferty / wpisz ID", "Wynik")
        )
        self.tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabela.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header = self.tabela.horizontalHeader()
        for col, width in ((0, 125), (2, 200), (3, 130)):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.Fixed)
            self.tabela.setColumnWidth(col, width)
        self.tabela.verticalHeader().hide()
        self.tabela.verticalHeader().setDefaultSectionSize(54)
        self.cele: dict[int, QComboBox] = {}
        self.wybor: dict[int, QCheckBox] = {}
        for row, (offer, _, _) in enumerate(dane):
            item = QTableWidgetItem(offer.sku)
            item.setText("")
            self.tabela.setItem(row, 0, item)
            check = QCheckBox(offer.sku)
            check.setChecked(True)
            check.setToolTip(offer.sku)
            check.setAccessibleName("Wybierz do aktualizacji: " + offer.sku)
            check.toggled.connect(lambda value, row=row: self._zaznacz_wiersz(row, value))
            self.wybor[row] = check
            self.tabela.setCellWidget(row, 0, check)
            title = QTableWidgetItem(offer.tytul)
            title.setToolTip(offer.tytul)
            item.setToolTip(offer.sku)
            self.tabela.setItem(row, 1, title)
            combo = QComboBox()
            combo.setEditable(True)
            combo.setPlaceholderText("Wybierz lub wpisz ID Allegro")
            combo.setAccessibleName(f"Oferta docelowa dla {offer.sku}")
            combo.currentTextChanged.connect(self.uniewaznij)
            self.cele[row] = combo
            self.tabela.setCellWidget(row, 2, combo)
            self.wynik(row, "Nie dopasowano")
        self.tabela.setMinimumHeight(190)
        selection = QHBoxLayout()
        for label, mode in (
            ("Zaznacz wszystkie", "wszystkie"),
            ("Odznacz wszystkie", "brak"),
            ("Tylko dopasowane", "dopasowane"),
        ):
            action = QPushButton(label)
            action.clicked.connect(lambda _, mode=mode: self.zaznacz(mode))
            selection.addWidget(action)
        box.addLayout(selection)
        box.addWidget(self.tabela, 1)
        detail = view.sekcja("2. Podgląd oferty")
        self.komunikat_wyniku = QLabel("Wybierz pozycję, aby zobaczyć jej stan.")
        self.komunikat_wyniku.setTextFormat(Qt.TextFormat.PlainText)
        self.komunikat_wyniku.setWordWrap(True)
        detail.addWidget(self.komunikat_wyniku)
        self.obrazy = ObrazyOferty(self, zdjecia, uruchom)
        self.finished.connect(lambda _: self.obrazy.zamknij())
        self._ostatni_podglad: tuple[PlanAktualizacji, int] | None = None
        self.widoki = QTabWidget()
        self.podglad_przed, self.podglad_po = PodgladOferty(self.obrazy), PodgladOferty(self.obrazy)
        self.widoki.addTab(self.podglad_przed, "Obecna oferta")
        self.widoki.addTab(self.podglad_po, "Po aktualizacji")
        self.szczegoly = QTextEdit()
        self.szczegoly.setReadOnly(True)
        self.szczegoly.setMinimumHeight(150)
        self.szczegoly.setPlainText(
            "Wybierz pola, dopasuj oferty i pobierz podgląd. Puste pola paczki nie usuwają danych."
        )
        self.widoki.addTab(self.szczegoly, "Lista zmian")
        self.widoki.setCurrentIndex(1)
        detail.addWidget(self.widoki, 1)
        self.widoki.currentChanged.connect(self.pokaz_roznice)
        self._wyczysc_podglad()
        self.tabela.itemSelectionChanged.connect(self.pokaz_roznice)
        self.podglad = QPushButton("Pobierz podgląd zmian")
        self.podglad.clicked.connect(self.przygotuj)
        self.zapisz_przycisk = QPushButton("Zatwierdź aktualizację…")
        self.zapisz_przycisk.setObjectName("primaryUstawien")
        self.zapisz_przycisk.setEnabled(False)
        self.zapisz_przycisk.clicked.connect(self.zapisz)
        self.sprawdz_przycisk = QPushButton("Sprawdź wyniki aktualizacji")
        self.sprawdz_przycisk.clicked.connect(self.sprawdz)
        self.ponow_przycisk = QPushButton("Przygotuj nową aktualizację…")
        self.ponow_przycisk.setToolTip(
            "Sprawdź zakończenie poprzednich operacji i rozwiąż ich blokady po potwierdzeniu."
        )
        self.ponow_przycisk.clicked.connect(self.rozwiaz_blokade)
        self.zatrzymaj = QPushButton("Zatrzymaj")
        self.zatrzymaj.clicked.connect(self.stop.set)
        self.zatrzymaj.setEnabled(False)
        footer = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        footer.button(QDialogButtonBox.StandardButton.Close).setText("Zamknij")
        footer.rejected.connect(self.reject)
        actions = QHBoxLayout()
        actions.addWidget(self.podglad)
        actions.addWidget(self.zapisz_przycisk)
        self.podsumowanie = QLabel()
        self.podsumowanie.setWordWrap(True)
        view.glowny.addWidget(self.podsumowanie)
        view.glowny.addLayout(actions)
        for button in (self.sprawdz_przycisk, self.ponow_przycisk, self.zatrzymaj):
            footer.addButton(button, QDialogButtonBox.ButtonRole.ActionRole)
        view.stopka(footer)
        self.footer = footer
        self.postep = QProgressBar()
        self.postep.setFormat("%v / %m pozycji")
        self.postep.hide()
        view.glowny.insertWidget(view.glowny.count() - 2, self.postep)
        self.postep_zmieniony.connect(self.postep.setValue)
        self._odswiez_gotowosc()
        self.setWindowState(self.windowState() | Qt.WindowState.WindowMaximized)

    def przygotuj_automatycznie(self) -> None:
        """Automatyczne odczyty i podgląd; zapis nadal wymaga potwierdzenia."""
        self.tryb_prosty = True
        for key, checkbox in self.pola.items():
            checkbox.setChecked(self.tylko_opublikowane or key in {"name", "description", "images"})
        self.setWindowTitle("Aktualizacja istniejących ofert — sprawdź i zatwierdź")
        self.podglad.setText("Odśwież podgląd zmian")
        self.dopasuj.setText("Ponów dopasowanie po SKU")
        instruction = QLabel(
            (
                "Tylko opublikowane oferty: tytuł, opis, zdjęcia, cena i ilość. "
                "Ilość pochodzi z bieżących ustawień paczki. "
                "Możesz odznaczyć pola, których nie chcesz zmieniać. "
                if self.tylko_opublikowane
                else "Automatycznie przygotujemy nowy tytuł, opis i zdjęcia z paczki. "
                "Cenę i ilość możesz dodać zaznaczając je powyżej. "
            )
            + "Brak opisu, zdjęć lub ceny zachowa obecne dane. "
            "Sprawdź podgląd i kliknij Zatwierdź aktualizację. "
            "Przy kilku pasujących ofertach wybierz właściwe ID i odśwież podgląd."
        )
        instruction.setWordWrap(True)
        layout = self.layout()
        if layout is not None:
            layout.addWidget(instruction)
        missing = tuple(i for i in self.wybrane() if not self.ident(i))
        if missing:
            self.seria(
                missing,
                lambda row: self.serwis.kandydaci(self.sesja, self.dane[row][0], self.aktualne),
                lambda row, value: self.ustaw_kandydatow(
                    row, cast(tuple[IstniejacaOferta, ...], value)
                ),
                po_zakonczeniu=self.przygotuj,
            )
        else:
            self.przygotuj()

    def _pola_pozycji(self, row: int, fields: frozenset[str]) -> frozenset[str]:
        if not self.tryb_prosty:
            return fields
        offer = self.dane[row][0]
        return fields - (
            ({"description"} if not offer.sekcje and not offer.opis.strip() else set())
            | ({"images"} if not offer.zdjecia else set())
            | ({"sellingMode"} if not offer.cena.strip() else set())
        )

    def wynik(self, row: int, text: str) -> None:
        title = text.split("\n", 1)[0]
        if title == "Sprawdź wynik":
            title = (
                "Oczekiwanie na Allegro"
                if "nadal przetwarza" in text or "PRZETWARZANIE:" in text
                else "Nie potwierdzono zmian"
            )
        elif title == "Błąd":
            title = "Błąd aktualizacji"
            if "ODRZUCONO:" in text:
                self.oczekujace.pop(row, None)
        self.stany_wynikow[row] = title
        item = QTableWidgetItem(title)
        details = {
            "Zaktualizowano": "Potwierdzono odczytem nowe dane oferty na Allegro.",
            "Bez zmian": "Dane są takie same. Nie wysłano aktualizacji.",
            "Podgląd gotowy": "Zmiany przygotowane, jeszcze niewysłane. Zatwierdź aktualizację.",
        }
        item.setToolTip(title + "\n" + details.get(title, text))
        self.tabela.setItem(row, 3, item)
        if hasattr(self, "podsumowanie"):
            self._odswiez_gotowosc()

    def wybrane(self) -> tuple[int, ...]:
        return tuple(i for i in range(len(self.dane)) if self.wybor[i].isChecked())

    def _zaznacz_wiersz(self, row: int, value: bool) -> None:
        self.wybor[row].setChecked(value)
        self._odswiez_gotowosc()

    def zaznacz(self, mode: str) -> None:
        if self.trwa:
            return
        ids = [self.ident(i) for i in range(len(self.dane))]
        for row, ident in enumerate(ids):
            chosen = mode == "wszystkie" or (
                mode == "dopasowane"
                and ident.isascii()
                and ident.isdigit()
                and ids.count(ident) == 1
            )
            self._zaznacz_wiersz(row, chosen)

    def _gotowe(self) -> tuple[int, ...]:
        return tuple(
            i
            for i in self.wybrane()
            if i in self.plany
            and self.plany[i].roznice
            and i not in self.oczekujace
            and self.stany_wynikow.get(i) != "Nie potwierdzono zmian"
        )

    def _odswiez_gotowosc(self) -> None:
        ready = self._gotowe()
        selected = self.wybrane()
        missing = sum(i not in self.plany for i in selected)
        unchanged = len(selected) - missing - len(ready)
        self.podsumowanie.setText(
            f"Zaznaczone: {len(selected)} · Gotowe do aktualizacji: {len(ready)} · "
            f"Bez zmian: {unchanged} · Bez podglądu / pominięte: {missing} · "
            f"Oczekujące na potwierdzenie: {len(self.oczekujace)}"
        )
        outcomes = (
            "Zaktualizowano",
            "Bez zmian",
            "Oczekiwanie na Allegro",
            "Nie potwierdzono zmian",
            "Błąd aktualizacji",
        )
        counts = {
            name: sum(value == name for value in self.stany_wynikow.values()) for name in outcomes
        }
        if any(counts.values()):
            self.podsumowanie.setText(
                self.podsumowanie.text()
                + "\nWynik: "
                + " · ".join(f"{name}: {count}" for name, count in counts.items())
            )
        self.zapisz_przycisk.setEnabled(bool(ready) and not self.trwa and self.aktualne())
        button_text = "Najpierw pobierz podgląd zmian"
        if ready:
            button_text = f"Zatwierdź aktualizację ({len(ready)})…"
        elif self.oczekujace:
            button_text = "Oczekiwanie na potwierdzenie Allegro"
        elif counts["Nie potwierdzono zmian"]:
            button_text = "Nie potwierdzono zmian — sprawdź wynik"
        elif counts["Zaktualizowano"]:
            button_text = "Aktualizacja zakończona"
        self.zapisz_przycisk.setText(button_text)
        self.zapisz_przycisk.setToolTip(
            "Zapis dotyczy tylko zaznaczonych ofert z gotowym podglądem zmian. "
            "Brak dopasowania, błąd lub brak zmian nie zatrzymuje pozostałych pozycji."
        )

    def ident(self, row: int) -> str:
        return self.cele[row].currentText().split(" ·", 1)[0].strip()

    def uniewaznij(self, *_: object) -> None:
        self.plany.clear()
        self.podglady_zapisow.clear()
        if hasattr(self, "zapisz_przycisk"):
            self._odswiez_gotowosc()
            self._wyczysc_podglad()
            self.szczegoly.setPlainText("Zmieniono pola lub dopasowanie. Pobierz nowy podgląd.")

    def seria(
        self,
        rows: tuple[int, ...],
        task: Callable[[int], object],
        ok: Callable[[int, object], None],
        *,
        po_zakonczeniu: Callable[[], None] | None = None,
    ) -> None:
        if self.trwa or not rows:
            return
        self.trwa = True
        self.postep.setRange(0, len(rows))
        self.postep.setValue(0)
        self.postep.show()
        self.stop.clear()
        self.praca_zmieniona.emit(True)
        self.tabela.setEnabled(False)
        self.dopasuj.setEnabled(False)
        self.kody_przycisk.setEnabled(False)
        self.podglad.setEnabled(False)
        self.zapisz_przycisk.setEnabled(False)
        self.zatrzymaj.setEnabled(True)
        for button in self.footer.buttons():
            button.setEnabled(button is self.zatrzymaj)
        for checkbox in self.pola.values():
            checkbox.setEnabled(False)

        def run() -> object:
            values: list[tuple[int, bool, object]] = []
            for number, row in enumerate(rows, 1):
                if self.stop.is_set() or not self.aktualne():
                    values.append((row, False, "Zatrzymano — nie rozpoczęto żądania"))
                    continue
                try:
                    values.append((row, True, task(row)))
                except BladAllegro as exc:
                    values.append((row, False, f"{exc.kod}: {exc}"))
                self.postep_zmieniony.emit(number)
            return values

        def finish() -> None:
            self.trwa = False
            self.postep.hide()
            self.praca_zmieniona.emit(False)
            self.footer.setEnabled(True)
            for button in self.footer.buttons():
                button.setEnabled(True)
            self.zatrzymaj.setEnabled(False)
            self.tabela.setEnabled(True)
            self.dopasuj.setEnabled(True)
            self.kody_przycisk.setEnabled(self.edycja is not None)
            self.podglad.setEnabled(True)
            for checkbox in self.pola.values():
                checkbox.setEnabled(True)
            self._odswiez_gotowosc()

        def done(value: object) -> None:
            for row, success, result in cast(list[tuple[int, bool, object]], value):
                if success:
                    ok(row, result)
                else:
                    self.plany.pop(row, None)
                    message = str(result)
                    label = (
                        "Sprawdź wynik"
                        if message.startswith(("NIEZNANY:", "PRZETWARZANIE:"))
                        else "Błąd"
                    )
                    self.wynik(row, label + "\n" + message)
            finish()
            if (
                self.tabela.currentRow() not in self.plany
                and self.tabela.currentRow() not in self.podglady_zapisow
                and self.plany
            ):
                self.tabela.selectRow(min(self.plany))
            self.pokaz_roznice()
            if po_zakonczeniu and self.aktualne() and not self.stop.is_set():
                QTimer.singleShot(0, po_zakonczeniu)

        def failed(code: str, message: str) -> None:
            self.plany.clear()
            self.szczegoly.setPlainText(f"{code}: {message}")
            finish()

        self.uruchom(run, done, failed)

    def ustaw_kandydatow(self, row: int, items: tuple[IstniejacaOferta, ...]) -> None:
        if self.tylko_opublikowane:
            items = tuple(item for item in items if item.status == "ACTIVE")
        combo = self.cele[row]
        combo.blockSignals(True)
        combo.clear()
        for item in items:
            status = {"ACTIVE": "Aktywna", "INACTIVE": "Szkic"}.get(item.status, item.status)
            combo.addItem(item.ident, item.ident)
            combo.setItemData(
                combo.count() - 1, status + " · " + item.tytul, Qt.ItemDataRole.ToolTipRole
            )
        auto = self.serwis.automatyczny(self.dane[row][0], items)
        combo.setCurrentIndex(
            next((i for i in range(combo.count()) if combo.itemData(i) == auto), -1)
        )
        combo.blockSignals(False)
        self.wynik(
            row,
            "Dopasowano SKU"
            if auto
            else "Brak opublikowanej oferty"
            if self.tylko_opublikowane and not items
            else "Wybierz ofertę lub wpisz ID",
        )

    def dopasowanie(self) -> None:
        self.uniewaznij()

        def ok(row: int, value: object) -> None:
            self.ustaw_kandydatow(row, cast(tuple[IstniejacaOferta, ...], value))

        self.seria(
            self.wybrane(),
            lambda row: self.serwis.kandydaci(self.sesja, self.dane[row][0], self.aktualne),
            ok,
        )

    def przygotuj(self) -> None:
        if self.trwa:
            return
        self.uniewaznij()
        rows = self.wybrane()
        targets = {i: self.ident(i) for i in rows}
        valid = tuple(
            i
            for i in rows
            if targets[i].isascii()
            and targets[i].isdigit()
            and list(targets.values()).count(targets[i]) == 1
        )
        for i in rows:
            if i not in valid:
                self.wynik(i, "Brak dopasowania" if not targets[i] else "Sprawdź ID / podwójny cel")
        if not valid:
            self.szczegoly.setPlainText(
                "Brak jednoznacznego celu. Dopasuj na koncie po SKU "
                "albo wybierz lub wpisz ID oferty."
            )
            return
        rows = valid
        fields = frozenset(k for k, v in self.pola.items() if v.isChecked())

        def ok(row: int, value: object) -> None:
            plan = cast(PlanAktualizacji, value)
            self.plany[row] = plan
            self.wynik(row, "Podgląd gotowy" if plan.roznice else "Bez zmian")

        self.seria(
            rows,
            lambda row: self.serwis.przygotuj(
                self.sesja,
                self.dane[row][0],
                targets[row],
                self._pola_pozycji(row, fields),
                self.dane[row][1],
                self.dane[row][2],
                self.aktualne,
                tylko_opublikowane=self.tylko_opublikowane,
            ),
            ok,
        )

    def _wyczysc_podglad(self) -> None:
        self._ostatni_podglad = None
        for preview in (self.podglad_przed, self.podglad_po):
            old = preview.takeWidget()
            if old is not None:
                old.deleteLater()
            label = QLabel("Wybierz ofertę i pobierz podgląd zmian, aby zobaczyć zdjęcia i opis.")
            label.setWordWrap(True)
            preview.setWidget(label)

    def _pokaz_wizualny(self, plan: PlanAktualizacji) -> None:
        index = self.widoki.currentIndex()
        if index not in (0, 1) or self._ostatni_podglad == (plan, index):
            return
        preview = self.podglad_po if index == 1 else self.podglad_przed
        try:
            oferta = plan.podglad(index == 1)
            data = json.loads(plan.baza.dane)
            if index == 1:
                data.update(json.loads(plan.pola))
            mode, stock = data.get("sellingMode") or {}, data.get("stock") or {}
            currency = (mode.get("price") or {}).get("currency") or ""
            preview.pokaz(
                oferta,
                oferta.sekcje,
                metadane=(
                    f"{oferta.cena} {currency} · Dostępna ilość: {stock.get('available', '—')}"
                ),
            )
            self._ostatni_podglad = (plan, index)
        except BladAllegro as exc:
            self._wyczysc_podglad()
            self.szczegoly.setPlainText(str(exc))

    def pokaz_roznice(self) -> None:
        row = self.tabela.currentRow()
        plan = self.plany.get(row) or self.podglady_zapisow.get(row)
        result = self.tabela.item(row, 3) if row >= 0 else None
        self.komunikat_wyniku.setText(
            result.toolTip() if result else "Wybierz pozycję, aby zobaczyć jej stan."
        )
        if plan:
            result = self.tabela.item(row, 3)
            status = result.toolTip() if result else ""
            text = (
                status
                + "\n\n"
                + f"ID Allegro: {plan.baza.ident} · SKU na koncie: {plan.baza.sku}\n\n"
            )
            if plan.baza.sku.strip() != self.dane[row][0].sku.strip():
                text += (
                    "Ręczny cel: SKU na koncie różni się od SKU paczki. Sprawdź wybraną ofertę.\n\n"
                )
            text += "\n\n".join(
                f"{name}\nTeraz: {podglad_wartosci(name, before)}\n"
                f"Po aktualizacji: {podglad_wartosci(name, after)}"
                for name, before, after in plan.roznice
            )
            if not plan.roznice:
                text += "Brak zmian względem obecnej oferty."
            self.szczegoly.setPlainText(text)
            self._pokaz_wizualny(plan)
        elif row >= 0:
            self._wyczysc_podglad()
            result = self.tabela.item(row, 3)
            self.szczegoly.setPlainText(result.toolTip() if result else "Pobierz podgląd zmian.")

    def zapisz(self) -> None:
        rows = self._gotowe()
        if self.trwa or not rows:
            self._odswiez_gotowosc()
            return
        if len({self.plany[i].baza.ident for i in rows}) != len(rows):
            return
        zakres = "\n".join(
            f"• {self.plany[i].oferta.sku} → ID {self.plany[i].baza.ident}: "
            + ", ".join(name for name, _, _ in self.plany[i].roznice)
            for i in rows[:20]
        )
        if len(rows) > 20:
            zakres += f"\n… oraz {len(rows) - 20} ofert z podglądu."
        if (
            potwierdz_aktualizacje(
                self,
                "Aktualizuj istniejące oferty Allegro",
                f"Konto: {self.sesja.konto.login} · {self.sesja.srodowisko.value}\n"
                f"Do aktualizacji: {len(rows)} ofert. "
                f"Pominięte z zaznaczenia: {len(self.wybrane()) - len(rows)}.\n"
                "Zmienimy tylko wymienione dane:\n" + zakres + "\n\n"
                "ID, produkt katalogowy, GPSR i status publikacji pozostaną bez zmian. "
                "Wybrane zdjęcia zastąpią galerię. "
                "Zdjęcia opisu zostaną przesłane do Allegro.\nKontynuować?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            != QMessageBox.StandardButton.Yes
        ):
            return
        plans = {i: self.plany.pop(i) for i in rows}
        self.podglady_zapisow.update(plans)
        self._odczyty = 0

        def zapisano(row: int, value: object) -> None:
            text = str(value)
            self.wynik(row, text)
            if text == "Sprawdź wynik":
                self.oczekujace[row] = plans[row].baza.ident
                self.wynik(
                    row,
                    "Oczekiwanie na Allegro\nAktualizacja przyjęta. "
                    "Program sprawdzi wynik automatycznie; nie wysyłaj ponownie.",
                )
                self.timer_wyniku.start()

        self.seria(
            rows,
            lambda row: self.serwis.zapisz(self.sesja, plans[row], self.aktualne),
            zapisano,
        )

    def edytuj_kody(self) -> None:
        if self.trwa or self.edycja is None:
            return
        selected = self.wybrane()
        targets = {i: self.ident(i) for i in selected}
        rows = tuple(
            i
            for i in selected
            if targets[i].isascii()
            and targets[i].isdigit()
            and list(targets.values()).count(targets[i]) == 1
        )
        ids = tuple(targets[i] for i in rows)
        if not ids:
            self.szczegoly.setPlainText(
                "Wybierz dopasowane pozycje lub wpisz ich dotychczasowe ID Allegro."
            )
            self.widoki.setCurrentWidget(self.szczegoly)
            return
        values = {self.ident(i): (self.dane[i][0].sku, self.dane[i][0].ean) for i in rows}
        editor = EdycjaOfertAllegro(
            self, self.edycja, self.sesja, ids, self.uruchom, self.aktualne, dane_paczki=values
        )
        editor.setWindowTitle("EAN i sygnatury (SKU) istniejących ofert Allegro")
        editor.info.setText(
            f"Wybrane ID: {len(rows)} · "
            f"Pominięte bez jednoznacznego celu: {len(selected) - len(rows)}. "
            "Pobierz oferty. Następnie wpisz nowe EAN/SKU albo wczytaj je z paczki. "
            "Sygnatura Allegro to SKU oferty. Zmiana EAN wymaga dopasowania produktu katalogowego."
        )
        editor.setWindowState(editor.windowState() | Qt.WindowState.WindowMaximized)
        self.trwa = True
        self.praca_zmieniona.emit(True)
        try:
            editor.exec()
        finally:
            self.trwa = False
            self.praca_zmieniona.emit(False)
            self.uniewaznij()
            editor.deleteLater()

    def rozwiaz_blokade(self) -> None:
        if self.trwa or not self.aktualne():
            return
        self.timer_wyniku.stop()
        selected = self.wybrane()
        targets = {i: self.ident(i) for i in selected}
        rows = tuple(
            i
            for i in selected
            if targets[i].isascii()
            and targets[i].isdigit()
            and list(targets.values()).count(targets[i]) == 1
        )
        if not rows:
            self.komunikat_wyniku.setText("Zaznacz pozycje z jednoznacznym ID oferty Allegro.")
            return
        for row in rows:
            self.plany.pop(row, None)
        fields = frozenset(key for key, box in self.pola.items() if box.isChecked())
        controls: dict[int, KontrolaPonownejAktualizacji] = {}
        service = PonownaAktualizacjaAllegro(self.serwis)

        def sprawdzono(row: int, value: object) -> None:
            control = cast(KontrolaPonownejAktualizacji, value)
            controls[row] = control
            self.wynik(row, "Poprzednia operacja zakończona\n" + control.powod)

        def zapytaj() -> None:
            if not controls or not self.aktualne():
                return
            summary = "\n".join(
                f"• {c.plan.oferta.sku} → ID {c.plan.baza.ident}"
                for c in list(controls.values())[:20]
            )
            answer = QMessageBox.question(
                self,
                "Nowa aktualizacja po zakończeniu poprzedniej",
                f"Sprawdzono poprzednie operacje: {len(controls)}. "
                f"Pominięte: {len(selected) - len(controls)}.\n" + summary + "\n\n"
                "Poprzednie operacje zakończyły się lub zostały odrzucone. "
                "Zachowamy ich rejestry w archiwum i przygotujemy nowy podgląd "
                "z obecnych danych Allegro. To nie oznacza potwierdzenia starego zapisu.\n"
                "Teraz nic nie zostanie wysłane. Nowy zapis będzie wymagał osobnego "
                "kliknięcia Zatwierdź aktualizację i potwierdzenia zakresu. Kontynuować?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return

            def odblokowano(row: int, value: object) -> None:
                self.plany[row] = cast(PlanAktualizacji, value)
                self.podglady_zapisow.pop(row, None)
                self.oczekujace.pop(row, None)
                self.wynik(row, "Podgląd gotowy")

            self.seria(
                tuple(controls),
                lambda row: service.potwierdz(self.sesja, controls[row], True, self.aktualne),
                odblokowano,
            )

        self.seria(
            rows,
            lambda row: service.sprawdz(
                self.sesja,
                self.dane[row][0],
                targets[row],
                self._pola_pozycji(row, fields),
                self.dane[row][1],
                self.dane[row][2],
                self.aktualne,
                tylko_opublikowane=self.tylko_opublikowane,
            ),
            sprawdzono,
            po_zakonczeniu=zapytaj,
        )

    def _sprawdz_oczekujace(self) -> None:
        if self._zamknieto or not self.aktualne() or self.stop.is_set():
            return
        if self.trwa:
            self.timer_wyniku.start()
            return
        if self._odczyty >= 3 or not self.oczekujace:
            return
        self._odczyty += 1
        self._sprawdz_cele(dict(self.oczekujace), automatycznie=True)

    def _sprawdz_cele(self, targets: dict[int, str], *, automatycznie: bool = False) -> None:
        def wynik(row: int, value: object) -> None:
            text = str(value)
            if text == "Zaktualizowano":
                self.oczekujace.pop(row, None)
            if self.ident(row) == targets[row]:
                self.wynik(row, text)

        def dalej() -> None:
            if automatycznie and self.oczekujace and self._odczyty < 3:
                self.timer_wyniku.start()

        self.seria(
            tuple(targets),
            lambda row: self.serwis.sprawdz(
                self.sesja, targets[row], self.aktualne, szczegoly=True
            ),
            wynik,
            po_zakonczeniu=dalej,
        )

    def sprawdz(self) -> None:
        self.timer_wyniku.stop()
        targets = {i: self.oczekujace.get(i) or self.ident(i) for i in self.wybrane()}
        self._sprawdz_cele({i: ident for i, ident in targets.items() if ident})

    def reject(self) -> None:
        self.timer_wyniku.stop()
        if self.trwa:
            self.stop.set()
            return
        self._zamknieto = True
        super().reject()
