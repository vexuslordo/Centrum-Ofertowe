"""Jeden formularz rabatu z jawnym kanałem, zakresem i podglądem cen."""

from dataclasses import dataclass
from pathlib import Path
from typing import cast

from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QHeaderView,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)
from shiboken6 import isValid

from vexlab.gui.producenci import Uruchom
from vexlab.gui.tekst_podgladu import etykieta
from vexlab.gui.ustawienia_ofert_premium import WidokUstawienOfert
from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.rabaty_paczki import CenaDoRabatu, RabatPozycji, przygotuj_rabaty
from vexlab.przypadki_uzycia.raport_rabatow import (
    EksportujRaportRabatow,
    RaportRabatow,
    WierszRaportuRabatu,
)
from vexlab.przypadki_uzycia.raport_wysylki import WynikRaportu


@dataclass(frozen=True)
class KanalRabatu:
    klucz: str
    nazwa: str
    pozycje: tuple[CenaDoRabatu, ...]
    pominiete: tuple[tuple[int, str], ...] = ()
    poprzednie: tuple[RabatPozycji, ...] = ()
    konto: str = ""
    srodowisko: str = ""
    rodzaj_ceny: str = "brutto"


class RabatyPaczki(QDialog):
    def __init__(
        self,
        parent: QWidget,
        kanaly: tuple[KanalRabatu, ...],
        zakresy: tuple[tuple[str, tuple[int, ...]], ...],
        domyslny_zakres: int,
        *,
        eksport: EksportujRaportRabatow | None = None,
        uruchom: Uruchom | None = None,
    ) -> None:
        super().__init__(parent)
        self.kanaly, self.zakresy = kanaly, zakresy
        self.eksport, self.uruchom = eksport, uruchom
        self._eksport_trwa = False
        self._raport: RaportRabatow | None = None
        self.wynik: tuple[RabatPozycji, ...] = ()
        self.wybrany_kanal = ""
        self._podglad: tuple[RabatPozycji, ...] = ()
        self.setWindowTitle("Rabat procentowy • paczka i produkty")
        self.resize(960, 620)
        self.widok = WidokUstawienOfert(
            self,
            "Rabat procentowy",
            "Ustaw zakres rabatu i sprawdź ceny przed zatwierdzeniem.",
            "Paczka i produkty",
        )
        layout = self.widok.sekcja("Zakres i rabat")
        layout.addWidget(etykieta("Ustaw rabat i sprawdź ceny przed zatwierdzeniem."))
        form = QFormLayout()
        self.widok.formularz(form)
        self.kanal = QComboBox()
        for k in kanaly:
            self.kanal.addItem(k.nazwa, k.klucz)
        self.zakres = QComboBox()
        for label, _ in zakresy:
            self.zakres.addItem(label)
        self.zakres.setCurrentIndex(domyslny_zakres)
        self.procent = QDoubleSpinBox()
        self.procent.setRange(0, 99.99)
        self.procent.setDecimals(2)
        self.procent.setMinimumHeight(36)
        self.procent.setSuffix(" %")
        self.procent.setAccessibleName("Rabat procentowy")
        form.addRow("Kanał i rodzaj ceny", self.kanal)
        form.addRow("Zastosuj do", self.zakres)
        form.addRow("Rabat", self.procent)
        layout.addLayout(form)
        layout.addWidget(
            etykieta(
                "Rabat liczony od ceny bazowej — kolejne ustawienia nie kumulują się. "
                "0% przywraca cenę bazową. Zmiana dla paczki zastępuje indywidualne rabaty "
                "w tym zakresie. Cała paczka obejmuje też produkty ukryte przez filtry."
            )
        )
        layout = self.widok.sekcja("Podgląd zmian", "package")
        self.tabela = QTableWidget(0, 7)
        self.tabela.setMinimumHeight(200)
        self.tabela.setShowGrid(False)
        self.tabela.verticalHeader().hide()
        self.tabela.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabela.setHorizontalHeaderLabels(
            ("SKU", "Produkt", "Cena bazowa", "Rabat", "Cena po rabacie", "Waluta", "Uwagi")
        )
        self.tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tabela, 1)
        self.info = etykieta("")
        layout.addWidget(self.info)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Apply | QDialogButtonBox.StandardButton.Cancel
        )
        self.zastosuj = buttons.button(QDialogButtonBox.StandardButton.Apply)
        self.zastosuj.clicked.connect(self._zapisz)
        self.anuluj = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        self.anuluj.setText("Anuluj")
        self.eksport_csv = buttons.addButton(
            "Eksportuj podgląd CSV…", QDialogButtonBox.ButtonRole.ActionRole
        )
        self.eksport_csv.clicked.connect(self._eksportuj_csv)
        buttons.rejected.connect(self.reject)
        self.widok.stopka(buttons)
        self.procent.valueChanged.connect(self.odswiez)
        self.kanal.currentIndexChanged.connect(self._wybor)
        self.zakres.currentIndexChanged.connect(self._wybor)
        self._wybor()
        for button in self.findChildren(QPushButton):
            button.setAutoDefault(False)

    def _wybor(self) -> None:
        k = self.kanaly[self.kanal.currentIndex()]
        rows = set(self.zakresy[self.zakres.currentIndex()][1])
        current = {p.wiersz: p for p in k.pozycje}
        rates = {
            r.procent
            for r in k.poprzednie
            if r.wiersz in rows and r.wiersz in current and r.pasuje(current[r.wiersz])
        }
        blocked = {i for i, _ in k.pominiete}
        eligible = {p.wiersz for p in k.pozycje if p.wiersz in rows and p.wiersz not in blocked}
        known = {
            r.wiersz for r in k.poprzednie if r.wiersz in eligible and r.pasuje(current[r.wiersz])
        }
        self.procent.blockSignals(True)
        self.procent.setValue(
            float(next(iter(rates))) if len(rates) == 1 and known == eligible else 0
        )
        self.procent.blockSignals(False)
        self.odswiez()

    def odswiez(self) -> None:
        if self._eksport_trwa:
            return
        self._podglad = ()
        self.wynik = ()
        k = self.kanaly[self.kanal.currentIndex()]
        rows = self.zakresy[self.zakres.currentIndex()][1]
        skipped = {i: reason for i, reason in k.pominiete if i in rows}
        selected = tuple(p for p in k.pozycje if p.wiersz in rows and p.wiersz not in skipped)
        error = ""
        try:
            self._podglad = przygotuj_rabaty(
                selected, format(self.procent.value(), ".2f"), k.poprzednie
            )
        except BladAllegro as exc:
            error = str(exc)
        changed = {r.wiersz: r for r in self._podglad}
        sources = {p.wiersz: p for p in k.pozycje}
        self.tabela.setRowCount(len(rows))
        report_rows = []
        for index, row in enumerate(rows):
            p, r = sources.get(row), changed.get(row)
            values = (
                p.sku if p else f"Pozycja {row + 1}",
                p.tytul if p else "—",
                r.bazowa if r else p.cena if p else "—",
                r.procent + "%" if r else "—",
                r.cena if r else "—",
                p.waluta if p else "—",
                skipped.get(row, ""),
            )
            report_rows.append(
                WierszRaportuRabatu(
                    row + 1,
                    values[0],
                    values[1],
                    values[2],
                    r.procent if r else "",
                    r.cena if r else "",
                    p.waluta if p else "",
                    "Pominięto" if row in skipped else "Podgląd",
                    values[6],
                )
            )
            for col, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setToolTip(value)
                self.tabela.setItem(index, col, item)
        self._raport = (
            RaportRabatow(
                k.konto,
                k.srodowisko,
                k.klucz,
                k.rodzaj_ceny,
                self.zakresy[self.zakres.currentIndex()][0],
                tuple(report_rows),
            )
            if self._podglad or (rows and len(skipped) == len(rows))
            else None
        )
        self.eksport_csv.setEnabled(
            self._raport is not None and self.eksport is not None and self.uruchom is not None
        )
        self.zastosuj.setEnabled(bool(self._podglad))
        self.zastosuj.setText(f"Zastosuj rabat • Produkty: {len(self._podglad)}")
        self.info.setText(
            f"Do zmiany: {len(self._podglad)} • Pominięte: {len(skipped)}. "
            + (error if error else "Zmienią się tylko ceny wybranego kanału w bieżącej paczce.")
        )

    def _zapisz(self) -> None:
        if self._podglad and not self._eksport_trwa:
            self.wynik = self._podglad
            self.wybrany_kanal = str(self.kanal.currentData())
            self.accept()

    def _eksportuj_csv(self) -> None:
        raport, service, run = self._raport, self.eksport, self.uruchom
        if self._eksport_trwa or raport is None or service is None or run is None:
            return
        name, _ = QFileDialog.getSaveFileName(
            self,
            "Eksport podglądu cen i rabatów",
            "rabaty-paczki.csv",
            "CSV (*.csv)",
            options=QFileDialog.Option.DontConfirmOverwrite,
        )
        if not name:
            return
        self._eksport_trwa = True
        for control in (
            self.kanal,
            self.zakres,
            self.procent,
            self.zastosuj,
            self.anuluj,
            self.eksport_csv,
        ):
            control.setEnabled(False)
        self.info.setText(f"Zapisywanie podglądu • Pozycje: {len(raport.wiersze)}…")

        def zakoncz() -> bool:
            if not isValid(self):
                return False
            self._eksport_trwa = False
            for control in (self.kanal, self.zakres, self.procent, self.anuluj):
                control.setEnabled(True)
            self.odswiez()
            return True

        def sukces(value: object) -> None:
            if zakoncz():
                result = cast(WynikRaportu, value)
                self.info.setText(
                    f"✓ Zapisano podgląd do CSV • Pozycje: {result.wiersze}. "
                    "Eksport nie zatwierdza rabatów."
                    + (
                        f" Pól zabezpieczonych jako tekst: {result.zabezpieczone_pola}."
                        if result.zabezpieczone_pola
                        else ""
                    )
                )

        def blad(_kod: str, message: str) -> None:
            if zakoncz():
                self.info.setText(message)

        run(lambda: service.wykonaj(Path(name), raport), sukces, blad)

    def reject(self) -> None:
        if self._eksport_trwa:
            self.info.setText("Poczekaj na zakończenie zapisu CSV.")
            return
        super().reject()
