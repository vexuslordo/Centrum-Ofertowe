"""Własne kopie ustawień oferty sklepu, bez zmian danych Allegro."""

from dataclasses import replace
from typing import cast

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from shiboken6 import isValid

from vexlab.gui.edytor_opisu import TekstWizualny, html_edytora
from vexlab.gui.producenci import Uruchom
from vexlab.gui.tekst_podgladu import bezpieczny_html
from vexlab.przypadki_uzycia.paczki_ofert import OfertaPodglad
from vexlab.przypadki_uzycia.prestashop import (
    BladPresta,
    KategoriaPresta,
    KonfiguracjaPresta,
    PolaczPresta,
)
from vexlab.przypadki_uzycia.szkice_presta import (
    OfertaPresta,
    SlownikiOfertPresta,
    WyslijProduktyPresta,
    cena_netto_presta,
)


class EdycjaOfertyPresta(QDialog):
    def __init__(
        self,
        parent: QWidget,
        oferta: OfertaPresta,
        kategorie: tuple[KategoriaPresta, ...],
        slowniki: SlownikiOfertPresta,
    ):
        super().__init__(parent)
        self.setWindowTitle("PrestaShop · niezależna oferta · zawsze nieaktywna")
        self.resize(800, 700)
        box = QVBoxLayout(self)
        form = QFormLayout()
        self.sku, self.tytul, self.ean, self.netto = [
            QLineEdit(v) for v in (oferta.sku, oferta.tytul, oferta.ean, oferta.netto)
        ]
        self.ilosc = QSpinBox()
        self.ilosc.setRange(0, 1_000_000)
        self.ilosc.setValue(oferta.ilosc)
        self.kategoria, self.producent, self.podatek = QComboBox(), QComboBox(), QComboBox()
        for k in kategorie:
            if k.aktywna:
                self.kategoria.addItem(k.nazwa, k.id)
        self.producent.addItem("Bez producenta", "0")
        self.podatek.addItem("Bez podatku", "0")
        for items, combo in (
            (slowniki.producenci, self.producent),
            (slowniki.podatki, self.podatek),
        ):
            for item in items:
                combo.addItem(item.nazwa, item.id)
        for combo, value in (
            (self.kategoria, oferta.kategoria),
            (self.producent, oferta.producent),
            (self.podatek, oferta.podatek),
        ):
            combo.setCurrentIndex(combo.findData(value))
        for label, field in (
            ("SKU / reference", self.sku),
            ("Tytuł sklepu", self.tytul),
            ("EAN-13", self.ean),
            ("Cena netto · " + oferta.waluta, self.netto),
            ("Ilość", self.ilosc),
            ("Kategoria", self.kategoria),
            ("Producent sklepu", self.producent),
            ("Reguła podatku", self.podatek),
        ):
            form.addRow(label, field)
        box.addLayout(form)
        self.opis = TekstWizualny(oferta.opis)
        self.skrot = QPlainTextEdit(oferta.skrot)
        self.skrot.setMaximumHeight(65)
        self.zdjecia = QPlainTextEdit("\n".join(oferta.zdjecia))
        self.zdjecia.setMaximumHeight(65)
        box.addWidget(QLabel("Opis sklepu"))
        box.addWidget(self.opis, 1)
        box.addWidget(QLabel("Krótki opis"))
        box.addWidget(self.skrot)
        box.addWidget(
            QLabel("Zdjęcia · adresy HTTPS lub referencje galerii VexLab, każdy w osobnym wierszu")
        )
        box.addWidget(self.zdjecia)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("Zachowaj")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Anuluj")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        box.addWidget(buttons)
        self.wynik = oferta
        self._source = oferta

    def accept(self) -> None:
        o = replace(
            self._source,
            sku=self.sku.text().strip(),
            tytul=self.tytul.text().strip(),
            ean=self.ean.text().strip(),
            netto=self.netto.text().strip(),
            ilosc=self.ilosc.value(),
            opis=html_edytora(self.opis.toHtml()),
            skrot=self.skrot.toPlainText(),
            kategoria=str(self.kategoria.currentData() or ""),
            producent=str(self.producent.currentData() or "0"),
            podatek=str(self.podatek.currentData() or "0"),
            zdjecia=tuple(x.strip() for x in self.zdjecia.toPlainText().splitlines() if x.strip()),
        )
        try:
            o.sprawdz()
        except BladPresta as exc:
            QMessageBox.warning(self, "PrestaShop", str(exc))
            return
        self.wynik = o
        super().accept()


class UstawieniaPaczekPresta(QDialog):
    def __init__(
        self,
        parent: QWidget,
        oferty: tuple[OfertaPodglad, ...],
        plany: dict[int, OfertaPresta],
        k: KonfiguracjaPresta,
        service: WyslijProduktyPresta,
        polacz: PolaczPresta,
        uruchom: Uruchom,
    ):
        super().__init__(parent)
        self.setWindowTitle("Ustawienia PrestaShop · niezależne od Allegro")
        self.resize(1100, 760)
        self._k, self._source = k, oferty
        self._zamkniete = False
        self.finished.connect(lambda _: setattr(self, "_zamkniete", True))
        self.kategorie: tuple[KategoriaPresta, ...] = ()
        self.slowniki = SlownikiOfertPresta((), ())
        self.oferty = {
            i: plany.get(
                i,
                OfertaPresta(
                    o.sku,
                    o.tytul,
                    bezpieczny_html(
                        o.opis
                        or "".join(e.tekst for row in o.sekcje for e in row if e.typ == "tekst")
                    ),
                    ean=o.ean,
                    kategoria=k.kategoria,
                    zdjecia=tuple(
                        dict.fromkeys(
                            (
                                *o.zdjecia,
                                *(e.adres for row in o.sekcje for e in row if e.typ == "obraz"),
                            )
                        )
                    ),
                ),
            )
            for i, o in enumerate(oferty)
        }
        box = QVBoxLayout(self)
        info = QLabel(
            f"Sklep: {k.adres} · sklep #{k.sklep} · język #{k.jezyk}\nProdukty "
            f"będą nieaktywne. Ceny netto w walucie bazowej sklepu; brak "
            f"przeliczenia waluty Allegro."
        )
        info.setWordWrap(True)
        box.addWidget(info)
        row = QHBoxLayout()
        self.kategoria, self.producent, self.podatek, self.ceny = (
            QComboBox(),
            QComboBox(),
            QComboBox(),
            QComboBox(),
        )
        self.kategoria.addItem("Wybierz kategorię…", "")
        self.producent.addItem("Bez producenta", "0")
        self.podatek.addItem("Wybierz regułę podatku…", None)
        self.podatek.addItem("Bez podatku", "0")
        for label, value in (
            ("Nie zmieniaj cen", ""),
            ("Cena paczki jako netto", "netto"),
            ("Cena paczki brutto → netto", "brutto"),
        ):
            self.ceny.addItem(label, value)
        self.vat = QDoubleSpinBox()
        self.vat.setRange(0, 100)
        self.vat.setValue(23)
        self.vat.setSuffix("%")
        self.vat.setToolTip(
            "Stawka tylko do przeliczenia brutto→netto. Regułę podatku sklepu wybierz osobno."
        )
        self.ilosc = QSpinBox()
        self.ilosc.setRange(0, 1_000_000)
        self.ilosc.setValue(1)
        for label, field in (
            ("Kategoria", self.kategoria),
            ("Producent", self.producent),
            ("Podatek", self.podatek),
            ("Ceny", self.ceny),
            ("VAT konwersji", self.vat),
            ("Ilość", self.ilosc),
        ):
            col = QVBoxLayout()
            col.addWidget(QLabel(label))
            col.addWidget(field)
            row.addLayout(col)
        box.addLayout(row)
        self.potwierdz_walute = QCheckBox(
            "Potwierdzam, że ceny źródłowe są w walucie bazowej tego sklepu"
        )
        self.potwierdz_walute.setToolTip(
            "Dotyczy kopiowania cen z paczki. Nie wykonujemy przeliczenia EUR/PLN."
        )
        box.addWidget(self.potwierdz_walute)
        apply = QPushButton("Zastosuj ustawienia do zaznaczonych / wszystkich")
        apply.clicked.connect(self._zastosuj)
        box.addWidget(apply)
        self.tabela = QTableWidget(0, 6)
        self.tabela.setHorizontalHeaderLabels(
            ["SKU sklepu", "Tytuł sklepu", "Netto", "Ilość", "Kategoria", "Status"]
        )
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabela.cellDoubleClicked.connect(lambda row, col: self._edytuj(row))
        self.tabela.horizontalHeader().setStretchLastSection(True)
        box.addWidget(self.tabela, 1)
        edit = QPushButton("Edytuj wszystkie dane wybranej oferty…")
        edit.clicked.connect(lambda: self._edytuj(self.tabela.currentRow()))
        box.addWidget(edit)
        self.status = QLabel("Pobieranie kategorii, producentów i podatków…")
        self.status.setWordWrap(True)
        box.addWidget(self.status)
        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        self.buttons.button(QDialogButtonBox.StandardButton.Save).setText(
            "Zachowaj ustawienia PrestaShop"
        )
        self.buttons.button(QDialogButtonBox.StandardButton.Save).setEnabled(False)
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Anuluj")
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        box.addWidget(self.buttons)
        self.wynik: dict[int, OfertaPresta] = {}
        self._pokaz()

        def pobierz() -> tuple[tuple[KategoriaPresta, ...], SlownikiOfertPresta]:
            return polacz.kategorie(k), service.api.slowniki(k)

        def gotowe(value: object) -> None:
            if not isValid(self) or self._zamkniete:
                return
            self.kategorie, self.slowniki = cast(
                tuple[tuple[KategoriaPresta, ...], SlownikiOfertPresta], value
            )
            for i, oferta in self.oferty.items():
                price = oferta.netto if oferta.waluta in {"", self.slowniki.waluta} else ""
                self.oferty[i] = replace(oferta, waluta=self.slowniki.waluta, netto=price)
            info.setText(info.text() + "\nWaluta bazowa: " + self.slowniki.waluta)
            self.potwierdz_walute.setText("Potwierdzam: ceny źródłowe są w " + self.slowniki.waluta)
            self._pokaz()
            for cat in self.kategorie:
                if cat.aktywna:
                    self.kategoria.addItem(cat.nazwa, cat.id)
            self.kategoria.setCurrentIndex(max(0, self.kategoria.findData(k.kategoria)))
            for items, combo in (
                (self.slowniki.producenci, self.producent),
                (self.slowniki.podatki, self.podatek),
            ):
                for item in items:
                    combo.addItem(item.nazwa, item.id)
            self.status.setText(
                "Wybierz ceny netto i regułę podatku. Dwuklik w ofertę otwiera "
                "jej niezależne ustawienia."
            )
            self.buttons.button(QDialogButtonBox.StandardButton.Save).setEnabled(True)

        def blad(code: str, message: str) -> None:
            if isValid(self) and not self._zamkniete:
                self.status.setText(
                    message + " Włącz GET: shops, languages, categories, manufacturers, "
                    "tax_rule_groups, configurations, currencies."
                )

        uruchom(pobierz, gotowe, blad)

    def _zastosuj(self) -> None:
        rows = sorted({i.row() for i in self.tabela.selectionModel().selectedRows()}) or list(
            self.oferty
        )
        if self.podatek.currentData() is None or not self.kategoria.currentData():
            QMessageBox.information(
                self, "PrestaShop", "Wybierz kategorię i regułę podatku (lub Bez podatku)."
            )
            return
        if self.ceny.currentData() and not self.potwierdz_walute.isChecked():
            self.status.setText("Potwierdź zgodność waluty cen źródłowych z walutą bazową sklepu.")
            return
        try:
            changed = {}
            for i in rows:
                o = self.oferty[i]
                price = o.netto
                if self.ceny.currentData():
                    price = cena_netto_presta(
                        self._source[i].cena,
                        self.ceny.currentData() == "brutto",
                        str(self.vat.value()),
                    )
                changed[i] = replace(
                    o,
                    netto=price,
                    ilosc=self.ilosc.value(),
                    kategoria=str(self.kategoria.currentData()),
                    producent=str(self.producent.currentData()),
                    podatek=str(self.podatek.currentData()),
                )
            self.oferty.update(changed)
            self._pokaz()
        except BladPresta:
            self.status.setText(
                "Nie wszystkie ceny źródłowe są liczbami. Ustaw ceny netto indywidualnie."
            )

    def _edytuj(self, row: int) -> None:
        if row not in self.oferty or not self.kategorie:
            return
        d = EdycjaOfertyPresta(self, self.oferty[row], self.kategorie, self.slowniki)
        if d.exec() == QDialog.DialogCode.Accepted:
            self.oferty[row] = d.wynik
            self._pokaz()
        d.deleteLater()

    def _pokaz(self) -> None:
        self.tabela.setRowCount(len(self.oferty))
        for i, o in self.oferty.items():
            try:
                o.sprawdz()
                status = "Gotowa · active=0"
            except BladPresta as exc:
                status = str(exc)
            for col, value in enumerate(
                (o.sku, o.tytul, o.netto, str(o.ilosc), o.kategoria, status)
            ):
                item = QTableWidgetItem(value)
                item.setToolTip(value)
                self.tabela.setItem(i, col, item)

    def accept(self) -> None:
        valid = {}
        for i, o in self.oferty.items():
            try:
                o.sprawdz()
                valid[i] = o
            except BladPresta:
                continue
        if not valid:
            self.status.setText(
                "Żadna oferta nie jest gotowa dla PrestaShop. Uzupełnij wymagane pola."
            )
            return
        if (
            len(valid) < len(self.oferty)
            and QMessageBox.question(
                self,
                "PrestaShop",
                f"Zachować {len(valid)} gotowych ofert? "
                f"{len(self.oferty) - len(valid)} niegotowych nie będzie wysłanych.",
            )
            != QMessageBox.StandardButton.Yes
        ):
            return
        self.wynik = valid
        super().accept()
