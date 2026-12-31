from dataclasses import replace

from PySide6.QtWidgets import QMessageBox, QProgressBar

from tests.gui import test_osadzone_przygotowanie as przygotowanie
from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.prezentacja_wysylki import licz_wyniki
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia

osadzone = przygotowanie.osadzone


def test_potwierdzenie_liczy_tylko_nowe_szkice_w_wybranym_zakresie(
    qtbot, nowe_produkty_fixture, monkeypatch
):
    nowe_produkty_fixture[1].znajdz_produkty = lambda *a: ()
    offer = nowe_produkty_fixture[4]
    d, jobs = panel(qtbot, nowe_produkty_fixture, (offer, replace(offer, sku="DRUGI")))
    d.przygotuj()
    wykonaj(jobs)
    d.wyniki = (
        WynikTworzenia(offer.sku, "Utworzono szkic", "Jest", "123"),
        WynikTworzenia("DRUGI", "Gotowa do utworzenia", "Gotowa"),
    )
    d.zaznacz_widoczne()
    asked = []
    monkeypatch.setattr(
        "vexlab.gui.nowe_szkice_allegro.potwierdz_szkice",
        lambda *args: asked.append(args[2]) or QMessageBox.StandardButton.No,
    )
    before = list(nowe_produkty_fixture[1].calls)
    before_jobs = len(jobs)
    d.tworz()
    assert "Zakres: 2" in asked[0] and "Do wysłania: 1" in asked[0]
    assert "Pominięte w tym zakresie: 1" in asked[0]
    assert "dla 1 pozycji" in asked[0]
    assert "Zapis lokalny: wyłączony" in asked[0]
    assert "INACTIVE" in asked[0] and "nie zostaną opublikowane" in asked[0]
    assert nowe_produkty_fixture[1].calls == before and len(jobs) == before_jobs


def test_przelicznik_ma_wlasne_jednostki_i_nie_wyglada_jak_nowa_wysylka(osadzone):
    page, d, api, jobs, _ = osadzone
    d.przygotuj()
    d.postep_etapu.emit("Przelicznik cen", 50, 169)
    d.postep.emit(65, "Przelicznik cen · TEST")
    assert page.centrum.uklad.postep_tytul.text() == "Ustawianie przelicznika cen"
    assert page.centrum.uklad.licznik.text() == "50 / 169 reguł cenowych"
    assert page.centrum.uklad.procent.text() == "30%"
    assert "Nie tworzy ofert ponownie" in d.info.text()
    assert page.centrum.uklad.odznaki_host.isHidden()
    assert len(page.centrum.uklad.stopka.findChildren(QProgressBar)) == 1
    wykonaj(jobs)
    assert "POST" not in api.calls


def test_po_wysylce_stopka_pokazuje_wynik_a_nie_zero_gotowych(osadzone):
    page, d, api, jobs, offers = osadzone
    przygotowanie.sprawdz(d, jobs)
    d.wyniki = (
        WynikTworzenia(offers[0].sku, "Utworzono szkic", "Zapisano", "123"),
        WynikTworzenia(offers[1].sku, "Wynik nieznany", "Sprawdź wynik"),
    )
    d._pokaz_wyniki()
    d._przyciski()
    page.centrum.odswiez(wymus=True)
    assert page.centrum.odznaka_wiersza(0) == ("Szkic zapisany", "zielony")
    assert page.centrum.odznaka_wiersza(1) == ("Sprawdź wynik", "zloty")
    assert page.centrum.uklad.licznik.text() == "1 / 2 utworzonych szkiców"
    assert page.centrum.uklad.procent.text() == "Wynik"
    assert "Wynik paczki" in page.centrum.uklad.postep_tytul.text()
    assert d.wynik_przycisk.text() == "Sprawdź wyniki (1)"
    assert not d.utworz_przycisk.isEnabled()
    assert page.centrum.uklad.odznaki_host.isHidden()
    assert "POST" not in api.calls


def test_zatrzymanie_ma_natychmiastowe_potwierdzenie_bez_cofania_zadan(osadzone):
    _, d, api, jobs, _ = osadzone
    d.przygotuj()
    d.anuluj.click()
    assert d.stop.is_set() and not d.anuluj.isEnabled()
    assert d.anuluj.text() == "Zatrzymywanie…"
    info = d.info.text()
    d.postep.emit(1, "TEST")
    assert d.info.text() == info and "pozostają w Allegro" in info
    wykonaj(jobs)
    assert "POST" not in api.calls


def test_podsumowanie_odroznia_gotowe_od_utworzonych_i_niepewnych():
    wyniki = (
        WynikTworzenia("1", "Gotowa do utworzenia", ""),
        WynikTworzenia("2", "Utworzono szkic", "", "123"),
        WynikTworzenia("3", "Wynik nieznany", ""),
        WynikTworzenia("4", "Odrzucono", ""),
        WynikTworzenia("5", "Już na Allegro", "", "456"),
    )
    counts = licz_wyniki(wyniki)
    assert (counts.utworzone, counts.niewyslane, counts.niepewne) == (1, 1, 1)
    assert counts.odrzucone == 1 and counts.istniejace == 1
    assert "Utworzone: 1" in counts.tekst and "Gotowe:" not in counts.tekst


def test_sprawdzanie_wynikow_pokazuje_licznik_biezacego_zaznaczenia(osadzone):
    _, d, api, jobs, offers = osadzone
    przygotowanie.sprawdz(d, jobs)
    d.wyniki = (
        WynikTworzenia(offers[0].sku, "Utworzono szkic", "Zapisano", "123"),
        WynikTworzenia(offers[1].sku, "Wynik nieznany", "Sprawdź wynik"),
    )
    d._pokaz_wyniki()
    d.tabela.clearSelection()
    d.tabela.selectRow(0)
    assert d.wynik_przycisk.text() == "Sprawdź wyniki (0)"
    assert not d.wynik_przycisk.isEnabled()
    assert "Zmień zaznaczenie" in d.wynik_przycisk.toolTip()
    d.tabela.selectRow(1)
    assert d.wynik_przycisk.text() == "Sprawdź wyniki (1)"
    assert d.wynik_przycisk.isEnabled()
    assert "POST" not in api.calls


def test_potwierdzenie_wyjasnia_osobny_etap_przelicznika(qtbot, nowe_szkice_fixture, monkeypatch):
    from vexlab.przypadki_uzycia.przelicznik_cen_allegro import PrzelicznikCen

    d, jobs = panel(qtbot, nowe_szkice_fixture)
    rule = PrzelicznikCen("kurs", ("allegro-cz",), d.sesja.konto.id, d.sesja.srodowisko.value)
    d.przygotuj()
    wykonaj(jobs)
    d.plany = (replace(d.plany[0], ustawienia=replace(d.plany[0].ustawienia, przelicznik=rule)),)
    asked = []
    monkeypatch.setattr(
        "vexlab.gui.nowe_szkice_allegro.potwierdz_szkice",
        lambda *args: asked.append(args[2]) or QMessageBox.StandardButton.No,
    )
    d.tworz()
    assert "Przelicznik cen: wybrany dla 1 szkiców" in asked[0]
    assert "bez ponownego tworzenia ofert" in asked[0]


def test_zamkniecie_podsumowania_przywraca_odznaki_przygotowania(osadzone):
    page, d, _, jobs, offers = osadzone
    przygotowanie.sprawdz(d, jobs)
    d.wyniki = (WynikTworzenia(offers[0].sku, "Utworzono szkic", "", "123"),)
    page.centrum.odswiez(wymus=True)
    assert page.centrum.uklad.odznaki_host.isHidden()
    d.reject()
    assert not page.centrum.uklad.odznaki_host.isHidden()


def test_utworzony_szkic_z_brakami_wymaga_uzupelnienia_a_nie_ponownej_wysylki():
    counts = licz_wyniki((WynikTworzenia("TEST", "Szkic do poprawy", "Brak danych", "123"),))
    assert counts.utworzone == 1 and counts.uzupelnienia == 1
    assert counts.niepewne == 0 and counts.niewyslane == 0
    assert "Szkice do uzupełnienia: 1" in counts.tekst


def test_utworzony_szkic_z_roznicami_nie_jest_liczony_jako_nieznany_zapis():
    rows = (
        WynikTworzenia("A", "Wymaga sprawdzenia", "Różnice opisu", "123", True),
        WynikTworzenia("B", "Wymaga sprawdzenia", "Nieznany wynik", "456", False),
    )
    result = licz_wyniki(rows)
    assert result.utworzone == 1 and result.niepewne == 1
    assert result.weryfikacja_tresci == 1 and "Treść/produkt do sprawdzenia: 1" in result.tekst


def test_odczytane_szkice_liczone_jako_utworzone_nadal_maja_przycisk_weryfikacji(osadzone):
    page, d, api, jobs, offers = osadzone
    przygotowanie.sprawdz(d, jobs)
    d.wyniki = tuple(
        WynikTworzenia(o.sku, "Wymaga sprawdzenia", "Opis do porównania", str(123 + i), True)
        for i, o in enumerate(offers)
    )
    d._pokaz_wyniki()
    d._przyciski()
    page.centrum.odswiez(wymus=True)
    assert page.centrum.uklad.licznik.text() == "2 / 2 utworzonych szkiców"
    assert d.wynik_przycisk.text() == "Sprawdź wyniki (2)"
    assert not d.utworz_przycisk.isEnabled()
    assert "POST" not in api.calls
