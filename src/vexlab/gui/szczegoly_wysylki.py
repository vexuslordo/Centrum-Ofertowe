"""Przeszukiwanie i kopiowanie niezmiennego odczytu wyników paczki."""

from collections.abc import Callable
from html import escape
from pathlib import Path
from typing import cast

from PySide6.QtCore import QItemSelectionModel, QSignalBlocker, Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from shiboken6 import isValid

from vexlab.gui.pomoc_wysylki_allegro import AKCJE_BEZPOSREDNIE, pomoc_wysylki
from vexlab.gui.prezentacja_wysylki import STANY_DO_SPRAWDZENIA
from vexlab.gui.producenci import Uruchom
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.przypadki_uzycia.raport_wysylki import (
    EksportujWynikiSzkicow,
    KontekstRaportu,
    WynikRaportu,
)


class SzczegolyWysylki(QDialog):
    def __init__(
        self,
        parent: QWidget,
        wyniki: tuple[WynikTworzenia, ...],
        konto: str,
        przejdz: Callable[[int], None],
        ponow: Callable[[tuple[int, ...]], None],
        mozna_ponowic: bool,
        *,
        popraw: Callable[[int, str], None] | None = None,
        sprawdz: Callable[[tuple[int, ...]], None] | None = None,
        do_sprawdzenia: frozenset[int] = frozenset(),
        zakres: frozenset[int] | None = None,
        raport_csv: EksportujWynikiSzkicow | None = None,
        kontekst_raportu: KontekstRaportu | None = None,
        uruchom: Uruchom | None = None,
    ) -> None:
        super().__init__(parent)
        self.wyniki, self.konto = wyniki, konto
        self.zakres = zakres
        self._liczba_zakresu = sum(zakres is None or i in zakres for i in range(len(wyniki)))
        self.raport_csv, self.kontekst_raportu, self.uruchom = raport_csv, kontekst_raportu, uruchom
        self._eksport_trwa = False
        self._przejdz, self._ponow = przejdz, ponow
        self._popraw = popraw
        self._mozna_ponowic = mozna_ponowic
        self._sprawdz, self.do_sprawdzenia = sprawdz, do_sprawdzenia
        self.widoczne: list[int] = []
        self.setWindowTitle("Szczegóły wysyłki — powody i wymagane poprawki")
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        self.setMinimumSize(700, 420)
        self.resize(1100, 700)
        box = QVBoxLayout(self)
        account = QLabel("Konto: " + konto + "\nPodgląd wyników z chwili otwarcia okna.")
        account.setTextFormat(Qt.TextFormat.PlainText)
        box.addWidget(account)
        row = QHBoxLayout()
        self.szukaj = QLineEdit()
        self.szukaj.setPlaceholderText("Szukaj SKU, ID Allegro lub fragmentu powodu…")
        self.szukaj.setAccessibleName("Wyszukaj w szczegółach wysyłki")
        self.szukaj.setClearButtonEnabled(True)
        self.filtr = QComboBox()
        self.filtr.addItems(("Do sprawdzenia", "Wszystkie oferty", "Wymagające uwagi"))
        self.filtr.setAccessibleName("Zakres szczegółów wysyłki")
        if zakres is not None:
            self.filtr.setCurrentIndex(1)
        elif not any(w.stan in STANY_DO_SPRAWDZENIA for w in wyniki):
            self.filtr.setCurrentIndex(2)
        row.addWidget(self.szukaj, 1)
        row.addWidget(self.filtr)
        box.addLayout(row)
        actions = QHBoxLayout()
        self.kopiuj_id = QPushButton("Kopiuj ID Allegro")
        self.kopiuj = QPushButton("Kopiuj szczegóły")
        self.przejdz = QPushButton("Przejdź do pozycji")
        self.popraw = QPushButton("Popraw wskazane pole…")
        self.popraw.clicked.connect(self._popraw_wiersz)
        self.zaznacz = QPushButton("Zaznacz widoczne")
        self.eksport_csv = QPushButton("Eksportuj CSV…")
        self.eksport_csv.setToolTip(
            "Zapisz wyłącznie zaznaczone widoczne wyniki do nowego pliku CSV."
        )
        self.eksport_csv.clicked.connect(self._eksportuj_csv)
        for control in (
            self.kopiuj_id,
            self.kopiuj,
            self.eksport_csv,
            self.przejdz,
            self.popraw,
            self.zaznacz,
        ):
            actions.addWidget(control)
        actions.addStretch()
        box.addLayout(actions)
        self.opis = QLabel()
        self.opis.setWordWrap(True)
        box.addWidget(self.opis)
        self.tabela = QTableWidget(0, 5)
        self.tabela.setAccessibleName("Powody niewysłania i wymagane poprawki ofert")
        self.tabela.setHorizontalHeaderLabels(
            ("SKU", "ID Allegro", "Status", "Pełny powód", "Co zrobić / gdzie poprawić")
        )
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        for column, width in enumerate((170, 140, 155, 330)):
            self.tabela.setColumnWidth(column, width)
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.verticalHeader().hide()
        self.tabela.verticalHeader().setDefaultSectionSize(62)
        box.addWidget(self.tabela, 1)
        self.szczegoly = QPlainTextEdit()
        self.szczegoly.setReadOnly(True)
        self.szczegoly.setAccessibleName("Pełny powód statusu oferty i co zrobić dalej")
        self.szczegoly.setMaximumHeight(190)
        box.addWidget(self.szczegoly)
        self.informacja = QLabel()
        self.informacja.setWordWrap(True)
        box.addWidget(self.informacja)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        self.zamknij = buttons.button(QDialogButtonBox.StandardButton.Close)
        self.zamknij.setText("Zamknij")
        buttons.rejected.connect(self.reject)
        self.ponow = buttons.addButton(
            "Sprawdź blokadę i ponów…", QDialogButtonBox.ButtonRole.ActionRole
        )
        self.sprawdz = buttons.addButton(
            "Sprawdź zaznaczone", QDialogButtonBox.ButtonRole.ActionRole
        )
        self.sprawdz.setObjectName("primary")
        self.sprawdz.setToolTip(
            "Tylko odczyt wyników Allegro. Wymaga aktualnego planu zaznaczonych pozycji."
        )
        self.sprawdz.clicked.connect(self._sprawdz_wybrane)
        box.addWidget(buttons)
        for control in self.findChildren(QPushButton):
            control.setAutoDefault(False)
            control.setDefault(False)
        self.szukaj.textChanged.connect(self.odswiez)
        self.filtr.currentIndexChanged.connect(self.odswiez)
        self.tabela.itemSelectionChanged.connect(self._wybor)
        self.tabela.currentCellChanged.connect(self._wybor)
        self.zaznacz.clicked.connect(self.tabela.selectAll)
        self.kopiuj.clicked.connect(self._kopiuj)
        self.kopiuj_id.clicked.connect(self._kopiuj_id)
        self.przejdz.clicked.connect(self._przejdz_wiersz)
        self.ponow.clicked.connect(self._ponow_wybrane)
        self.odswiez()

    def wybrane(self) -> tuple[int, ...]:
        return tuple(
            self.widoczne[row]
            for row in sorted(i.row() for i in self.tabela.selectionModel().selectedRows())
            if 0 <= row < len(self.widoczne)
        )

    def odswiez(self) -> None:
        selected = set(self.wybrane())
        row = self.tabela.currentRow()
        current = self.widoczne[row] if 0 <= row < len(self.widoczne) else -1
        text = self.szukaj.text().strip().casefold()
        without_warnings = {
            "Gotowa do utworzenia",
            "Utworzono szkic",
            "Szkic kompletny",
            "Już na Allegro",
        }
        self.widoczne = [
            i
            for i, w in enumerate(self.wyniki)
            if (self.zakres is None or i in self.zakres)
            and (
                self.filtr.currentIndex() == 1
                or self.filtr.currentIndex() == 0
                and w.stan in STANY_DO_SPRAWDZENIA
                or self.filtr.currentIndex() == 2
                and w.stan not in without_warnings
            )
            and text in (w.sku + " " + w.ident + " " + w.stan + " " + w.komunikat).casefold()
        ]
        with QSignalBlocker(self.tabela):
            self.tabela.clearSelection()
            self.tabela.setRowCount(len(self.widoczne))
            for i, source in enumerate(self.widoczne):
                w = self.wyniki[source]
                for j, value in enumerate(
                    (w.sku, w.ident or "—", w.stan, w.komunikat, pomoc_wysylki(w).kroki)
                ):
                    item = QTableWidgetItem(value)
                    item.setToolTip("<pre>" + escape(value) + "</pre>")
                    self.tabela.setItem(i, j, item)
            preserved = selected.intersection(self.widoczne)
            if not preserved and self.widoczne:
                preserved = {current if current in self.widoczne else self.widoczne[0]}
            for i, source in enumerate(self.widoczne):
                if source in preserved:
                    self.tabela.selectionModel().select(
                        self.tabela.model().index(i, 0),
                        QItemSelectionModel.SelectionFlag.Select
                        | QItemSelectionModel.SelectionFlag.Rows,
                    )
            current = current if current in preserved else next(iter(sorted(preserved)), -1)
            pos = self.widoczne.index(current) if current >= 0 else -1
            self.tabela.setCurrentCell(
                pos, 0 if pos >= 0 else -1, QItemSelectionModel.SelectionFlag.NoUpdate
            )
        self.informacja.clear()
        self._wybor()

    def _popraw_wiersz(self) -> None:
        indices = self.wybrane()
        if len(indices) != 1 or self._popraw is None or self._eksport_trwa:
            return
        index = indices[0]
        help = pomoc_wysylki(self.wyniki[index])
        if help.akcja not in AKCJE_BEZPOSREDNIE:
            return
        self.accept()
        self._popraw(index, help.akcja)

    def _tekst(self, index: int) -> str:
        w = self.wyniki[index]
        return (
            f"SKU: {w.sku}\nID Allegro: {w.ident or '—'}\nStatus: {w.stan}\n"
            f"{w.komunikat}\n{pomoc_wysylki(w).kroki}"
        ).strip()

    def _wybor(self, *_: object) -> None:
        indices = self.wybrane()
        self.opis.setText(
            f"Wyświetlono {len(self.widoczne)} z {self._liczba_zakresu} ofert "
            f"· wybrano {len(indices)}. "
            "Wybierz wiersz, aby przeczytać pełny powód."
        )
        row = self.tabela.currentRow()
        self.szczegoly.setPlainText(
            self._tekst(self.widoczne[row]) if 0 <= row < len(self.widoczne) else ""
        )
        idle = not self._eksport_trwa
        for control in (self.szukaj, self.filtr, self.tabela, self.zamknij):
            control.setEnabled(idle)
        self.kopiuj.setEnabled(idle and bool(indices))
        self.kopiuj_id.setEnabled(idle and any(self._id(i) for i in indices))
        self.przejdz.setEnabled(idle and len(indices) == 1)
        help = pomoc_wysylki(self.wyniki[indices[0]]) if len(indices) == 1 else None
        self.popraw.setText(help.przycisk if help and help.przycisk else "Popraw wskazane pole…")
        self.popraw.setEnabled(
            idle
            and self._popraw is not None
            and help is not None
            and help.akcja in AKCJE_BEZPOSREDNIE
        )
        self.ponow.setEnabled(idle and bool(indices) and self._mozna_ponowic)
        self.eksport_csv.setEnabled(
            idle
            and bool(indices)
            and self.raport_csv is not None
            and self.uruchom is not None
            and self.kontekst_raportu is not None
        )
        self.sprawdz.setText(f"Sprawdź zaznaczone ({len(indices)})")
        self.sprawdz.setEnabled(
            idle
            and bool(indices)
            and self._sprawdz is not None
            and set(indices).issubset(self.do_sprawdzenia)
        )
        self.zaznacz.setEnabled(idle and bool(self.widoczne))

    def _id(self, index: int) -> str:
        value = self.wyniki[index].ident
        return value if value and value.isascii() and value.isdigit() else ""

    def _kopiuj(self) -> None:
        indices = self.wybrane()
        if indices:
            QApplication.clipboard().setText(
                "Konto: " + self.konto + "\n\n" + "\n\n".join(self._tekst(i) for i in indices)
            )
            self.informacja.setText(f"Skopiowano szczegóły {len(indices)} pozycji.")

    def _kopiuj_id(self) -> None:
        indices = self.wybrane()
        ids = tuple(dict.fromkeys(self._id(i) for i in indices if self._id(i)))
        if ids:
            QApplication.clipboard().setText("\n".join(ids))
            omitted = sum(not self._id(i) for i in indices)
            self.informacja.setText(
                f"Skopiowano {len(ids)} ID Allegro. Pozycje bez prawidłowego ID: {omitted}."
            )

    def _przejdz_wiersz(self) -> None:
        indices = self.wybrane()
        if len(indices) == 1:
            self.accept()
            self._przejdz(indices[0])

    def _ponow_wybrane(self) -> None:
        indices = self.wybrane()
        if indices and self._mozna_ponowic:
            self.accept()
            self._ponow(indices)

    def _sprawdz_wybrane(self) -> None:
        indices = self.wybrane()
        if indices and self._sprawdz is not None and set(indices).issubset(self.do_sprawdzenia):
            self.accept()
            self._sprawdz(indices)

    def _eksportuj_csv(self) -> None:
        service, context, run = self.raport_csv, self.kontekst_raportu, self.uruchom
        indices = self.wybrane()
        if self._eksport_trwa or not indices or service is None or context is None or run is None:
            return
        selected = tuple(self.wyniki[i] for i in indices)
        name, _ = QFileDialog.getSaveFileName(
            self,
            "Eksport zaznaczonych wyników",
            "wyniki-zaznaczonych-allegro.csv",
            "CSV (*.csv)",
            options=QFileDialog.Option.DontConfirmOverwrite,
        )
        if not name:
            return
        self._eksport_trwa = True
        self.informacja.setText(f"Zapisywanie {len(selected)} pozycji do CSV…")
        self._wybor()

        def ok(value: object) -> None:
            if not isValid(self):
                return
            self._eksport_trwa = False
            result = cast(WynikRaportu, value)
            self.informacja.setText(
                f"Zapisano {result.wiersze} pozycji do CSV."
                + (
                    f" Pól zapisanych jako tekst arkusza: {result.zabezpieczone_pola}."
                    if result.zabezpieczone_pola
                    else ""
                )
            )
            self._wybor()

        def failed(_code: str, message: str) -> None:
            if isValid(self):
                self._eksport_trwa = False
                self.informacja.setText(message)
                self._wybor()

        run(lambda: service.wykonaj(Path(name), selected, context), ok, failed)

    def reject(self) -> None:
        if self._eksport_trwa:
            self.informacja.setText("Trwa zapis CSV. Zaczekaj na wynik przed zamknięciem okna.")
            return
        super().reject()
