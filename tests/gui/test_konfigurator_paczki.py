"""Konfigurator deleguje do tego samego przygotowania i nie omija potwierdzeń."""

from dataclasses import replace

import pytest
from PySide6.QtCore import QPoint, QRect
from PySide6.QtWidgets import QDialog, QMessageBox

from tests.gui.test_osadzone_przygotowanie import osadzone as osadzone
from tests.gui.test_osadzone_przygotowanie import sprawdz
from vexlab.gui.design_system import zastosuj_motyw
from vexlab.gui.ustawienia_sprzedazy_allegro import DaneSprzedazyAllegro
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.przypadki_uzycia.powloka import Motyw


def wizard(osadzone):
    page, d, _, _, _ = osadzone
    page.centrum.uklad.tryby.setCurrentIndex(0)
    w = page.centrum.konfigurator
    w.odswiez()
    return w, d


def test_kroki_zachowuja_ustawienia_i_nie_wykonuja_zadan(osadzone):
    page, d, api, jobs, _ = osadzone
    w, _ = wizard(osadzone)
    before = dict(d.ustawienia)
    for i in (0, 3, 5, 6, 1, 0):
        w.przejdz(i)
        assert w.pages.currentIndex() == i
    assert not jobs and "POST" not in api.calls and d.ustawienia == before
    w.ilosc.setValue(8)
    assert d.ilosc.value() == 8
    w.zaawansowane.click()
    assert page.centrum.uklad.tryby.currentIndex() == 1
    assert d.ilosc.value() == 8
    d.ilosc.setValue(9)
    page.centrum.uklad.tryby.setCurrentIndex(0)
    assert w.ilosc.value() == 9


def test_pusty_zakres_nie_zamienia_sie_w_cala_paczke(osadzone, monkeypatch):
    w, d = wizard(osadzone)
    called = []
    monkeypatch.setattr(d, "edytuj_masowo", lambda: called.append(d.wybrane()))
    w.zakres.setCurrentIndex(1)
    w.lista.clearSelection()
    w.wykonaj("masowa")
    assert not called and "Pusty zakres" in w.komunikat.text()
    w.lista.selectRow(1)
    w.wykonaj("masowa")
    assert called == [(1,)]
    w.zakres.setCurrentIndex(2)
    w.produkt.setCurrentIndex(0)
    w.wykonaj("masowa")
    assert called[-1] == (0,)
    w.zakres.setCurrentIndex(0)
    w.wykonaj("masowa")
    assert called[-1] == (0, 1)


def test_cala_paczka_obejmuje_takze_ukryte_przez_filtr(osadzone, monkeypatch):
    page, d, _, _, _ = osadzone
    w, _ = wizard(osadzone)
    page.centrum.szukaj.setText("DRUGI")
    assert d.tabela.isRowHidden(0)
    called = []
    monkeypatch.setattr(d, "edytuj_masowo", lambda: called.append(d.wybrane()))
    w.wykonaj("masowa")
    assert called == [(0, 1)] and not d.tabela.isRowHidden(0)


def test_punkt_roboczy_przywraca_ceny_ilosci_i_krok_bez_wysylki(osadzone):
    _, d, api, jobs, _ = osadzone
    w, _ = wizard(osadzone)
    original = d.oferty
    w.ilosc.setValue(4)
    w.przejdz(3)
    w.zapisz_roboczo()
    d.oferty = (replace(d.oferty[0], cena="999"), d.oferty[1])
    w.ilosc.setValue(7)
    w.przejdz(6)
    w.przywroc_robocze()
    assert d.oferty == original and d.ilosc.value() == 4 and w.krok == 3
    assert not jobs and "POST" not in api.calls
    assert "Ponownie sprawdź" in w.komunikat.text()


def test_punkt_nie_nadpisuje_wyslanych_wynikow_i_zmiany_sesji(osadzone):
    w, d = wizard(osadzone)
    w.zapisz_roboczo()
    w.ilosc.setValue(7)
    d.wyniki = (WynikTworzenia(d.oferty[0].sku, "Utworzono szkic", "", "123"),)
    w.przywroc_robocze()
    assert d.ilosc.value() == 7 and d.wyniki[0].ident == "123"
    d.zmiana_sesji()
    w.odswiez()
    assert not w.aktywne["wyslij"].isEnabled() and not w.zapisz.isEnabled()
    w.przywroc_robocze()
    assert d.ilosc.value() == 7


def test_dostawa_otwiera_wlasciwy_krok_istniejacego_formularza(osadzone, monkeypatch):
    w, d = wizard(osadzone)
    steps = []

    def inspect(dialog):
        steps.append(dialog.tabs.currentIndex())
        dialog.reject()
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(DaneSprzedazyAllegro, "exec", inspect)
    before = dict(d.ustawienia)
    w.wykonaj("dostawa")
    w.wykonaj("gpsr")
    assert steps == [1, 0] and d.ustawienia == before


def test_wysylka_nadal_wymaga_potwierdzenia_z_domyslnym_nie(osadzone, monkeypatch):
    _, d, api, jobs, _ = osadzone
    w, _ = wizard(osadzone)
    assert not w.aktywne["wyslij"].isEnabled()
    sprawdz(d, jobs)
    w.przejdz(6)
    assert w.aktywne["wyslij"].isEnabled()
    confirmations = []

    def no(*args):
        confirmations.append(args)
        return QMessageBox.StandardButton.No

    monkeypatch.setattr("vexlab.gui.nowe_szkice_allegro.potwierdz_szkice", no)
    n = len(jobs)
    w.wykonaj("wyslij")
    assert confirmations and confirmations[-1][-1] == QMessageBox.StandardButton.No
    assert len(jobs) == n and "POST" not in api.calls


@pytest.mark.parametrize("motyw", [Motyw.CIEMNY, Motyw.JASNY])
def test_responsywny_konfigurator_z_widoczna_stopka(osadzone, qtbot, qapp, motyw):
    page, _, _, _, _ = osadzone
    zastosuj_motyw(qapp, motyw)
    w, _ = wizard(osadzone)
    root = page.window()
    for width, height in ((1536, 864), (1366, 768), (900, 720)):
        root.resize(width, height)
        for step in (0, 3, 5, 6):
            w.przejdz(step)
            qapp.processEvents()
            for button in (w.wstecz, w.zapisz, w.zaawansowane):
                qtbot.waitUntil(
                    lambda b=button: w.rect().contains(QRect(b.mapTo(w, QPoint()), b.size()))
                )
            scroll = w.pages.currentWidget()
            qtbot.waitUntil(lambda scroll=scroll: scroll.horizontalScrollBar().maximum() == 0)
    assert w.isVisible()


def test_punkt_roboczy_przywraca_takze_baze_rabatu(osadzone, monkeypatch):
    from tests.gui.test_rabaty_paczki import ustaw

    w, d = wizard(osadzone)
    before = d._ustawienia(0).cena or d.oferty[0].cena
    w.zapisz_roboczo()
    ustaw(monkeypatch, 10)
    w.wykonaj("rabat")
    discounted = d._ustawienia(0).cena
    assert discounted != before and d.rabaty.rabaty["allegro"]
    w.przywroc_robocze()
    assert (d._ustawienia(0).cena or d.oferty[0].cena) == before
    assert not d.rabaty.rabaty["allegro"]
    w.wykonaj("rabat")
    assert d._ustawienia(0).cena == discounted


def test_zakonczenie_przygotowania_czysci_sesyjny_punkt(osadzone):
    w, d = wizard(osadzone)
    w.zapisz_roboczo()
    assert w.punkt is not None
    d.reject()
    w.odswiez()
    assert w.punkt is None and not w.przywroc.isEnabled()
    assert all(not button.property("gotowy") for button in w.kroki)
    assert not w.aktywne["wyslij"].isEnabled()


def test_wstrzymanie_pracy_i_blokada_edycji_w_konfiguratorze(osadzone):
    w, d = wizard(osadzone)
    d._zadanie(lambda: None, lambda _: None, "Sprawdzanie paczki")
    w.odswiez()
    assert w.wstrzymaj.isVisibleTo(w)
    assert not w.zakres.isEnabled() and not w.aktywne["masowa"].isEnabled()
    w.wstrzymaj.click()
    assert d.stop.is_set() and not w.wstrzymaj.isEnabled()
    function, success, _ = osadzone[3][-1]
    success(function())


def test_podsumowanie_odswieza_kolejne_ceny_przed_sprawdzeniem(osadzone):
    w, d = wizard(osadzone)
    w.przejdz(6)
    for value in ("90.00", "80.00"):
        d.ustawienia[0] = replace(d._ustawienia(0), cena=value)
        d._uniewaznij_wiersze((0,))
        w.odswiez()
        assert w.tabela.item(0, 1).text().startswith(value + " PLN")


def test_odmowa_edycji_jest_widoczna_takze_poza_podsumowaniem(osadzone):
    w, d = wizard(osadzone)
    d.wyniki = (WynikTworzenia(d.oferty[0].sku, "Utworzono szkic", "", "123"),)
    w.przejdz(3)
    w.wykonaj("gpsr")
    assert "już utworzoną" in w.komunikat.text()
    assert w.komunikat.isVisibleTo(w)


def test_motyw_calego_programu_ma_pierwszenstwo_przed_lokalna_paleta(osadzone, qapp, qtbot):
    from PySide6.QtGui import QColor, QPalette

    page, _, _, _, _ = osadzone
    w, _ = wizard(osadzone)
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor("#ffffff"))
    palette.setColor(QPalette.ColorRole.Text, QColor("#000000"))
    w.setPalette(palette)
    page.setPalette(palette)
    for theme, bg, panel in (
        (Motyw.CIEMNY, "#070b14", "#121A2B"),
        (Motyw.JASNY, "#f1f4f9", "#F3F7FC"),
        (Motyw.CIEMNY, "#070b14", "#121A2B"),
    ):
        zastosuj_motyw(qapp, theme)
        qtbot.waitUntil(lambda bg=bg: w.grab().toImage().pixelColor(4, 4).name() == bg)
        assert panel in page.styleSheet()
        page.centrum.uklad.tryby.setCurrentIndex(1)
        footer = page.centrum.uklad.stopka
        expected_footer = "#121a2b" if theme == Motyw.CIEMNY else "#f3f7fc"
        qtbot.waitUntil(
            lambda expected=expected_footer, footer=footer: (
                footer.grab().toImage().pixelColor(5, footer.height() // 2).name() == expected
            )
        )
        page.centrum.uklad.tryby.setCurrentIndex(0)
        assert (
            w.lokalnie.palette()
            .color(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText)
            .lightness()
            > 70
        )
    zastosuj_motyw(qapp, Motyw.CIEMNY)


def test_karta_ustawien_jest_wyzsza_tylko_tyle_ile_potrzeba(osadzone, qtbot, qapp):
    page, _, _, _, _ = osadzone
    w, _ = wizard(osadzone)
    page.window().resize(1536, 864)
    w.przejdz(0)
    qapp.processEvents()
    settings, products = w.karty[0]
    qtbot.waitUntil(lambda: settings.width() < products.width())
    assert settings.height() < products.height()
    assert w.root.contentsMargins().left() >= 10


def test_lista_pokazuje_dane_jak_tryb_zaawansowany(osadzone):
    from vexlab.gui.wiersze_nowych_ofert import WierszNowejOferty

    w, d = wizard(osadzone)
    assert w.lista.isColumnHidden(0)
    assert isinstance(w.lista.itemDelegateForColumn(1), WierszNowejOferty)
    assert isinstance(w.lista.itemDelegateForColumn(4), WierszNowejOferty)
    assert w.lista.item(0, 1).text() == d.oferty[0].tytul
    assert w.lista.item(0, 4).text() == w.centrum.odznaka_wiersza(0)[0]
    d.ilosc.setValue(17)
    w.odswiez()
    assert w.lista.item(0, 3).text() == "17"
    assert w.lista.cellWidget(0, 5) is not None


def test_wynik_wysylki_widoczny_w_konfiguratorze_przed_koncem_serii(osadzone):
    page, d, _, jobs, _ = osadzone
    w, _ = wizard(osadzone)
    sprawdz(d, jobs)
    w.przejdz(6)
    d.trwa = True
    d.etap_postepu = "Wysyłka szkiców Allegro"
    before = d.wyniki[0]
    d._rozpoczeto_na_zywo(0)
    w.odswiez()
    assert d.wyniki[0] == before  # Stan przejściowy nie zmienia rejestru/wyniku.
    assert page.centrum.odznaka_wiersza(0)[0] == "W trakcie"
    assert "W trakcie" in w.tabela.item(0, 2).text()
    result = WynikTworzenia(d.oferty[0].sku, "Utworzono szkic", "Zapis potwierdzony", "12345678")
    d._wynik_na_zywo(0, result)
    w.odswiez()
    assert page.centrum.odznaka_wiersza(0)[0] == "Szkic zapisany"
    assert "Zapis potwierdzony" in w.tabela.item(0, 2).text()
    assert not w.aktywne["ponow_poprawione"].isEnabled()
    d.trwa = False
