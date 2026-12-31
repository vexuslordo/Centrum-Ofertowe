"""Jedno zlecenie operatora, odrębne plany i wyniki Allegro / PrestaShop."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, cast

from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.ustawienia_presta_ofert import UstawieniaPaczekPresta
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.przypadki_uzycia.prestashop import BladPresta, KonfiguracjaPresta, PolaczPresta
from vexlab.przypadki_uzycia.seria_szkicow_allegro import (
    ObserwatorSeriiSzkicow,
    WyslijSerieSzkicow,
    ZlecenieSeriiSzkicow,
)
from vexlab.przypadki_uzycia.szkice_presta import OfertaPresta, WynikPresta, WyslijProduktyPresta
from vexlab.rdzen.kontrakty import BladTechniczny

if TYPE_CHECKING:
    from vexlab.gui.centrum_nowych_ofert import CentrumNowychOfert
    from vexlab.gui.nowe_szkice_allegro import DialogNowychSzkicow


@dataclass(frozen=True)
class RaportKanalow:
    allegro: tuple[WynikTworzenia, ...]
    presta: tuple[tuple[int, WynikPresta], ...]


class KanalyPrzygotowania:
    def __init__(
        self,
        d: "DialogNowychSzkicow",
        service: WyslijProduktyPresta,
        czytaj: Callable[[], KonfiguracjaPresta],
        polacz: PolaczPresta,
    ):
        self.d, self.service, self.czytaj, self.polacz = d, service, czytaj, polacz
        self.zrodlo = d.oferty
        self.plany: dict[int, OfertaPresta] = {}
        self.robocze: dict[int, OfertaPresta] = {}
        self.wyniki: dict[int, WynikPresta] = {}
        self.konfiguracja: KonfiguracjaPresta | None = None
        self.stopka: CentrumNowychOfert | None = None
        self.widok = QWidget()
        box = QVBoxLayout(self.widok)
        box.setContentsMargins(0, 0, 0, 0)
        self.wybor = QWidget()
        row = QHBoxLayout(self.wybor)
        row.setContentsMargins(0, 0, 0, 0)
        self.allegro, self.presta = QCheckBox("Allegro"), QCheckBox("PrestaShop")
        self.allegro.setChecked(True)
        row.addWidget(self.allegro)
        row.addWidget(self.presta)
        self.ustaw = QPushButton("Ustawienia PrestaShop…")
        self.opis = QLabel("PrestaShop: własne ustawienia oferty. Zawsze active=0.")
        self.opis.setWordWrap(True)
        box.addWidget(self.ustaw)
        box.addWidget(self.opis)
        self.raport = QPushButton("Wyniki PrestaShop…")
        self.raport.setEnabled(False)
        self.raport.clicked.connect(self.pokaz_raport)
        box.addWidget(self.raport)
        box.addStretch(1)
        self.ustaw.clicked.connect(self.edytuj)
        for control in (self.allegro, self.presta):
            control.toggled.connect(self._zmien)
        self._kolumna = d.tabela.columnCount()
        d.tabela.setColumnCount(self._kolumna + 1)
        d.tabela.setHorizontalHeaderItem(self._kolumna, QTableWidgetItem("PrestaShop"))
        d.tabela.setColumnWidth(self._kolumna, 160)
        d.tabela.setColumnHidden(self._kolumna, True)

    def pokaz_raport(self) -> None:
        dialog = QDialog(self.d)
        dialog.setWindowTitle("PrestaShop · wyniki wysyłki")
        dialog.resize(780, 500)
        layout = QVBoxLayout(dialog)
        text = "\n\n".join(
            f"{w.sku} · {w.stan} · ID: {w.ident or '—'}\n{w.powod}"
            for _, w in sorted(self.wyniki.items())
        )
        view = QPlainTextEdit(text)
        view.setReadOnly(True)
        layout.addWidget(view)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText("Zamknij")
        copy = buttons.addButton("Kopiuj raport", QDialogButtonBox.ButtonRole.ActionRole)
        copy.clicked.connect(lambda: QApplication.clipboard().setText(text))
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.exec()
        dialog.deleteLater()

    def _zmien(self) -> None:
        table = self.d.tabela
        table.setColumnHidden(self._kolumna, not self.presta.isChecked())
        table.horizontalHeader().setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Interactive
            if self.presta.isChecked()
            else QHeaderView.ResizeMode.Stretch,
        )
        if self.presta.isChecked():
            table.setColumnWidth(1, max(320, table.columnWidth(1)))
        self.d._przyciski()
        self.pokaz()

    def zakres(self) -> tuple[int, ...]:
        return self.d.wybrane() or tuple(
            i for i in range(len(self.d.oferty)) if not self.d.tabela.isRowHidden(i)
        )

    def gotowe(self) -> tuple[tuple[int, ...], tuple[int, ...]]:
        rows = self.zakres()
        a = tuple(
            i
            for i in rows
            if self.allegro.isChecked() and i < len(self.d.plany) and self.d._mozna_wyslac(i)
        )
        p = tuple(
            i
            for i in rows
            if self.presta.isChecked()
            and i in self.plany
            and self.wyniki.get(i, WynikPresta("", "", "")).stan
            not in {"Nieaktywne", "Już w sklepie"}
        )
        return a, p

    def przyciski(self) -> None:
        d = self.d
        enabled = not d.trwa and not d.nieaktualny
        for w in (self.allegro, self.presta, self.ustaw):
            w.setEnabled(enabled)
        self.raport.setEnabled(enabled and bool(self.wyniki))
        if not self.presta.isChecked():
            if not self.allegro.isChecked():
                d.utworz_przycisk.setEnabled(False)
                d.utworz_przycisk.setToolTip("Wybierz kanał docelowy.")
            return
        a, p = self.gotowe()
        lokalny_brak = bool(
            a
            and d.katalog_uzytkownika
            and d.zapis_lokalny.isChecked()
            and not d.producent_lokalny.currentText().strip()
        )
        d.utworz_przycisk.setText(f"Wyślij · Allegro {len(a)} / Presta {len(p)}")
        d.utworz_przycisk.setEnabled(enabled and bool(a or p) and not lokalny_brak)
        d.utworz_przycisk.setToolTip(
            "Jedno potwierdzenie, własne ustawienia i wynik każdego kanału. "
            "PrestaShop zawsze nieaktywne."
        )
        pending = sum(
            w.stan not in {"Nieaktywne", "Już w sklepie"}
            for i, w in self.wyniki.items()
            if i in self.zakres()
        )
        if self.wyniki and not d.trwa:
            from vexlab.gui.prezentacja_wysylki import licz_wyniki

            # The embedding coordinator supplies its footer directly, without searching widgets.
            if self.stopka is not None:
                centrum = self.stopka
                a_done = licz_wyniki(d.wyniki).utworzone
                p_done = sum(w.stan == "Nieaktywne" for w in self.wyniki.values())
                centrum.uklad.postep_tytul.setText("Wynik kanałów · nieaktywne oferty")
                centrum.uklad.licznik.setText(f"Allegro: {a_done} · PrestaShop: {p_done}")
                centrum.uklad.procent.setText("Wynik")
                centrum.postep.setRange(0, max(1, len(d.oferty) * 2))
                centrum.postep.setValue(a_done + p_done)
                centrum.uklad.odznaki_host.hide()
        if pending:
            d.wynik_przycisk.show()
            d.wynik_przycisk.setEnabled(enabled)
            d.wynik_przycisk.setText("Sprawdź wyniki obu kanałów")

    def edytuj(self) -> None:
        if self.d.trwa or self.d.nieaktualny:
            return
        try:
            k = self.czytaj().sprawdz()
            if not k.sklep or not k.jezyk:
                raise BladPresta("WYBOR", "W Integracjach PrestaShop wybierz sklep i język.")
        except BladTechniczny as exc:
            QMessageBox.information(self.d, "Ustawienia PrestaShop", str(exc))
            return
        old = self.robocze if self.konfiguracja == k else {}
        dialog = UstawieniaPaczekPresta(
            self.d, self.zrodlo, old, k, self.service, self.polacz, self.d.uruchom
        )
        if dialog.exec() == QDialog.DialogCode.Accepted and not self.d.nieaktualny:
            try:
                if self.czytaj().sprawdz() != k:
                    raise BladPresta(
                        "KONTO", "Zmieniono konfigurację sklepu. Otwórz ustawienia ponownie."
                    )
                self.wyniki = {
                    i: w
                    for i, w in self.wyniki.items()
                    if self.konfiguracja == k and self.plany.get(i) == dialog.wynik.get(i)
                }
                self.konfiguracja = k
                self.plany = dialog.wynik
                self.robocze = dict(dialog.oferty)
                self.presta.setChecked(True)
                self.pokaz()
                self.d._przyciski()
            except BladTechniczny as exc:
                QMessageBox.warning(self.d, "PrestaShop", str(exc))
        dialog.deleteLater()

    def pokaz(self) -> None:
        for i in range(len(self.d.oferty)):
            w = self.wyniki.get(i)
            item = QTableWidgetItem(
                w.stan if w else "Gotowa · active=0" if i in self.plany else "Ustaw dane PrestaShop"
            )
            item.setToolTip(
                (w.powod + ("\nID PrestaShop: " + w.ident if w.ident else ""))
                if w
                else "Osobne dane sklepu. Nie zmienia ustawień Allegro."
            )
            self.d.tabela.setItem(i, self._kolumna, item)
        self.opis.setText(
            f"PrestaShop: {len(self.plany)} przygotowanych · "
            f"{sum(w.stan == 'Nieaktywne' for w in self.wyniki.values())} "
            f"nieaktywnych produktów."
        )

    def tworz(self) -> None:
        if self.d.trwa or self.d.nieaktualny:
            return
        a, p = self.gotowe()
        if not self.plany or self.konfiguracja is None:
            self.edytuj()
            return
        if not a and not p:
            return
        text = (
            f"Allegro: {len(a)} nowych szkiców INACTIVE.\n"
            f"PrestaShop: {len(p)} nieaktywnych produktów (active=0).\n"
            f"Sklep: {self.konfiguracja.adres} · #{self.konfiguracja.sklep}\n\n"
            "Każdy kanał użyje własnego tytułu, opisu, SKU, EAN, ceny, ilości, kategorii i zdjęć. "
            "Cena PrestaShop jest netto w walucie bazowej sklepu.\n"
            "Istniejących produktów PrestaShop nie nadpisujemy. Wyniki i blokady "
            "obu kanałów są niezależne.\n"
            "Etapy wykonają się kolejno w jednej operacji. Żadne oferty nie będą aktywowane."
        )
        if a:
            text += "\nKonto Allegro: " + self.d.sesja.konto.login
            if any(self.d.plany[i].ustawienia.nowy for i in a):
                text += "\nAllegro: wysyłka może utworzyć nowe produkty w katalogu Allegro."
            if self.d.katalog_uzytkownika and self.d.zapis_lokalny.isChecked():
                text += (
                    "\nZapis lokalny Allegro włączony: " + self.d.producent_lokalny.currentText()
                )
        if (
            QMessageBox.question(
                self.d,
                "Wyślij do wybranych kanałów",
                text,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            == QMessageBox.StandardButton.Yes
        ):
            self.wyslij(False)

    def wyslij(self, sprawdzenie: bool) -> None:
        d = self.d
        if d.trwa or d.nieaktualny or self.konfiguracja is None:
            return
        k = self.konfiguracja
        try:
            if self.czytaj().sprawdz() != k:
                raise BladPresta(
                    "KONTO", "Zmieniono ustawienia PrestaShop. Przygotuj oferty ponownie."
                )
        except BladTechniczny as exc:
            QMessageBox.warning(d, "PrestaShop", str(exc))
            return
        rows = self.zakres()
        a, p = self.gotowe()
        plany_a, poprzednie = d.plany, d.wyniki
        do_a = frozenset(a)
        zaznacz_a = self.allegro.isChecked()
        plans = tuple((i, self.plany[i]) for i in rows if i in self.plany)
        lokalny = d.katalog_uzytkownika if d.zapis_lokalny.isChecked() else None
        producent = d.producent_lokalny.currentText().strip()
        previous_p = dict(self.wyniki)

        def praca() -> RaportKanalow:
            wynik_a = poprzednie
            if zaznacz_a and plany_a:
                wynik_a = WyslijSerieSzkicow(d.serwis, lokalny, d.kontrola_duplikatow).wykonaj(
                    ZlecenieSeriiSzkicow(
                        d.sesja, plany_a, rows, poprzednie, do_a, producent, sprawdzenie
                    ),
                    ObserwatorSeriiSzkicow(
                        d.stop.is_set,
                        lambda: d.nieaktualny,
                        d.postep.emit,
                        d.lokalny_status.emit,
                        d.katalog_zmieniony.emit,
                        d.postep_etapu.emit,
                        d.plan_zmieniony.emit,
                    ),
                )
            result = dict(previous_p)
            common = ""
            waluta = ""
            if not d.stop.is_set():
                try:
                    waluta = self.service.sprawdz_sklep(k)
                except BladPresta as exc:
                    common = str(exc)
            for nr, (i, o) in enumerate(plans):
                d.postep_etapu.emit("PrestaShop · nieaktywne produkty", nr, len(plans))
                if d.stop.is_set() or d.nieaktualny or common:
                    result[i] = previous_p.get(
                        i,
                        WynikPresta(
                            o.sku, "Wstrzymano", common or "Zatrzymano na polecenie użytkownika."
                        ),
                    )
                    continue
                if not sprawdzenie and i not in p:
                    continue
                d.postep.emit(i + 1, "PrestaShop · " + o.sku)
                try:
                    result[i] = self.service.wykonaj(
                        k, o, d.stop.is_set, sprawdzenie=sprawdzenie, waluta_sklepu=waluta
                    )
                except BladPresta as exc:
                    result[i] = self.service.wynik_bledu(k, o, str(exc))
                    if exc.kod in {
                        "REJESTR",
                        "UPRAWNIENIA",
                        "LIMIT",
                        "SIEC",
                        "AKTYWNOSC",
                        "ODPOWIEDZ",
                        "SERWER",
                    }:
                        common = str(exc)
                except BladTechniczny as exc:
                    result[i] = self.service.wynik_bledu(k, o, str(exc))
            if not d.stop.is_set():
                d.postep_etapu.emit("PrestaShop · nieaktywne produkty", len(plans), len(plans))
            return RaportKanalow(wynik_a, tuple(result.items()))

        def gotowe(value: object) -> None:
            report = cast(RaportKanalow, value)
            d.wyniki, self.wyniki = report.allegro, dict(report.presta)
            d._pokaz_wyniki()
            self.pokaz()
            from vexlab.gui.nowe_szkice_allegro import podsumuj_wysylke

            summary_a = (
                podsumuj_wysylke(tuple(w for i, w in enumerate(report.allegro) if i in rows))
                if zaznacz_a
                else "pominięto"
            )
            done = sum(w.stan == "Nieaktywne" for w in self.wyniki.values())
            pending = sum(
                w.stan not in {"Nieaktywne", "Już w sklepie"} for w in self.wyniki.values()
            )
            existing = sum(w.stan == "Już w sklepie" for w in self.wyniki.values())
            d.podsumowanie.ustaw_kanaly(
                f"Allegro: {summary_a}\nPrestaShop: {done} nieaktywnych · "
                f"{existing} już w sklepie · {pending} do sprawdzenia"
            )
            d.podsumowanie.show()
            d.info.setText(
                "Osobny wynik PrestaShop jest w kolumnie sklepu. Nie wysyłaj "
                "ponownie niepewnych produktów."
            )
            d.katalog_zmieniony.emit()

        d._zadanie(praca, gotowe, "Wysyłka do Allegro / PrestaShop")
