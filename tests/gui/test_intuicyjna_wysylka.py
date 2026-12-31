from dataclasses import replace

import pytest
from PySide6.QtWidgets import QMessageBox

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from tests.gui.test_osadzone_przygotowanie import osadzone as osadzone
from vexlab.gui.wynik_wysylki_ui import stan_wysylki
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia


@pytest.mark.parametrize(
    "stan,ident,tekst,grupa",
    [
        ("Do poprawy", "", "Do poprawy", "popraw"),
        ("Odrzucono", "", "Błąd wysyłki", "bledy"),
        ("Wstrzymano", "", "Wstrzymane", "wstrzymane"),
        ("Wynik nieznany", "", "Sprawdź wynik", "sprawdz"),
        ("Wymaga sprawdzenia", "123", "Sprawdź wynik", "sprawdz"),
        ("Utworzono szkic", "123", "Szkic zapisany", "zapisane"),
        ("Utworzono szkic", "", "Sprawdź wynik", "sprawdz"),
        ("Opublikowane", "123", "Opublikowane", "istniejace"),
    ],
)
def test_status_ma_jednoznaczne_znaczenie(stan, ident, tekst, grupa):
    result = stan_wysylki(WynikTworzenia("SKU", stan, "", ident))
    assert (result.tekst, result.grupa) == (tekst, grupa)


def test_klikniecie_grupy_zaznacza_tylko_jej_pozycje(qtbot, nowe_szkice_fixture):
    offer = nowe_szkice_fixture[4]
    w, _ = panel(qtbot, nowe_szkice_fixture, (offer, replace(offer, sku="DRUGI")))
    w.wyniki = (
        WynikTworzenia(offer.sku, "Utworzono szkic", "", "123"),
        WynikTworzenia("DRUGI", "Do poprawy", "Brak producenta GPSR"),
    )
    w._pokaz_wyniki()
    w.podsumowanie.grupy["popraw"].click()
    assert w.wybrane() == (1,)
    assert "Zapisano 1 z 2" in w.podsumowanie.tytul.text()
    assert w.pomoc_wysylki.przycisk.text() == "Uzupełnij GPSR…"


@pytest.mark.parametrize("zgoda", [False, True])
def test_kontynuacja_sprawdza_przed_potwierdzeniem_i_nie_wysyla_zapisanych_lub_niepewnych(
    qtbot, nowe_szkice_fixture, monkeypatch, zgoda
):
    offer = nowe_szkice_fixture[4]
    offers = tuple(replace(offer, sku=str(i)) for i in range(3))
    w, jobs = panel(qtbot, nowe_szkice_fixture, offers)
    w.przygotuj()
    wykonaj(jobs)
    w.wyniki = (
        WynikTworzenia("0", "Gotowa do utworzenia", ""),
        WynikTworzenia("1", "Utworzono szkic", "", "123"),
        WynikTworzenia("2", "Wynik nieznany", ""),
    )
    asked = []
    monkeypatch.setattr(
        "vexlab.gui.nowe_szkice_allegro.potwierdz_szkice",
        lambda *a: (
            asked.append(a)
            or (QMessageBox.StandardButton.Yes if zgoda else QMessageBox.StandardButton.No)
        ),
    )
    w.sprawdz_i_wyslij_pozostale()
    assert not asked and w.trwa
    wykonaj(jobs)
    qtbot.waitUntil(lambda: bool(asked))
    assert w.wybrane() == (0,)
    assert "Do wysłania: 1" in asked[0][2]
    assert "POST" not in nowe_szkice_fixture[1].calls
    assert w.wyniki[1].ident == "123" and w.wyniki[2].stan == "Wynik nieznany"
    if zgoda:
        wykonaj(jobs)
        assert nowe_szkice_fixture[1].calls.count("POST") == 1
        assert w.wyniki[1].ident == "123" and w.wyniki[2].stan == "Wynik nieznany"


def test_zapisany_szkic_otwiera_podglad_bez_nowej_wysylki(qtbot, nowe_szkice_fixture):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.wyniki = (WynikTworzenia(w.oferty[0].sku, "Utworzono szkic", "Zapisano", "123"),)
    w._pokaz_wyniki()
    ids = []
    w.otworz_szkic_zadane.connect(ids.append)
    w.pomoc_wysylki.przycisk.click()
    assert ids == ["123"] and not jobs
    assert "POST" not in nowe_szkice_fixture[1].calls


def test_pewne_odrzucenie_limitem_mozna_sprawdzic_i_wznowic_bez_zmiany_danych(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.przygotuj()
    wykonaj(jobs)
    w.wyniki = (WynikTworzenia(w.oferty[0].sku, "Odrzucono", "Limit zapisów Allegro (429)."),)
    w._zmienione.clear()
    asked = []
    monkeypatch.setattr(
        "vexlab.gui.nowe_szkice_allegro.potwierdz_szkice",
        lambda *a: asked.append(a) or QMessageBox.StandardButton.No,
    )
    w.sprawdz_i_wyslij_pozostale()
    wykonaj(jobs)
    qtbot.waitUntil(lambda: bool(asked))
    assert w.wyniki[0].stan == "Gotowa do utworzenia"
    assert "POST" not in nowe_szkice_fixture[1].calls


def test_podsumowanie_zachowuje_osobny_wynik_prestashop(qtbot):
    from vexlab.gui.podsumowanie_wysylki import PodsumowanieWysylki

    w = PodsumowanieWysylki()
    qtbot.addWidget(w)
    w.ustaw((), True)
    w.ustaw_kanaly("PrestaShop: 2 nieaktywnych")
    w.ustaw((), True)
    assert w.kanaly.text() == "PrestaShop: 2 nieaktywnych" and not w.kanaly.isHidden()
    assert w.ponow.isHidden()


def test_po_zmianie_danych_nie_pokazuje_juz_gotowego_w_podsumowaniu(qtbot, nowe_szkice_fixture):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.przygotuj()
    wykonaj(jobs)
    w.ilosc.setValue(8)
    assert w._status_podsumowania(0).grupa != "gotowe"


def test_odrzucenie_autoryzacji_prowadzi_do_polaczenia(qtbot, nowe_szkice_fixture):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.wyniki = (WynikTworzenia(w.oferty[0].sku, "Odrzucono", "HTTP 401"),)
    w._pokaz_wyniki()
    seen = []
    w.polaczenie_zadane.connect(lambda: seen.append(True))
    w.pomoc_wysylki.przycisk.click()
    assert seen == [True] and not jobs


def test_opublikowane_nie_sa_liczone_jako_niepewne():
    from vexlab.gui.prezentacja_wysylki import licz_wyniki

    counts = licz_wyniki((WynikTworzenia("SKU", "Opublikowane", "", "123"),))
    assert counts.istniejace == 1 and counts.niepewne == 0


def test_limit_odczytu_nie_jest_opisywany_jako_brak_danych():
    result = stan_wysylki(
        WynikTworzenia("SKU", "Do poprawy", "Limit Allegro (HTTP 429). Spróbuj za 60 s.")
    )
    assert result.tekst == "Wstrzymane"


def test_ukryty_zakres_nie_zamienia_kontynuacji_w_wysylke_calej_paczki(osadzone):
    page, d, api, jobs, offers = osadzone
    d.przygotuj()
    wykonaj(jobs)
    d.wyniki = (
        WynikTworzenia(offers[0].sku, "Gotowa do utworzenia", ""),
        WynikTworzenia(offers[1].sku, "Do poprawy", "Brak EAN"),
    )
    d._pokaz_wyniki()
    page.centrum.odswiez(wymus=True)
    page.centrum.szukaj.setText(offers[1].sku)
    assert d.tabela.isRowHidden(0)
    before = len(jobs)
    d.sprawdz_i_wyslij_pozostale()
    assert len(jobs) == before and not d.trwa
    assert "Wyłącz filtry" in d.info.text()
    assert "POST" not in api.calls


@pytest.mark.parametrize(
    "publication,label",
    [
        ("ACTIVE", "Opublikowane"),
        ("INACTIVE", "Szkic na Allegro"),
        ("ENDED", "Zakończona"),
        ("ACTIVATING", "W trakcie publikacji"),
    ],
)
def test_wykryty_dubel_pokazuje_odczytany_stan_publikacji(publication, label):
    from vexlab.gui.wynik_wysylki_ui import stan_wysylki
    from vexlab.przypadki_uzycia.duplikaty_allegro import IstniejacaOferta, wynik_duplikatow

    result = wynik_duplikatow("SKU", (IstniejacaOferta("123", "Produkt", "SKU", publication),))
    assert stan_wysylki(result).tekst == label
    assert stan_wysylki(result).grupa == "istniejace"


def test_aktywny_dubel_ma_id_aktywnej_oferty():
    from vexlab.przypadki_uzycia.duplikaty_allegro import IstniejacaOferta, wynik_duplikatow

    result = wynik_duplikatow(
        "SKU",
        (
            IstniejacaOferta("111", "Produkt", "SKU", "INACTIVE"),
            IstniejacaOferta("222", "Produkt", "SKU", "ACTIVE"),
        ),
    )
    assert result.stan == "Opublikowane" and result.ident == "222"


def test_podsumowanie_domyslnie_zwarte_i_rozwijane(qtbot):
    from vexlab.gui.podsumowanie_wysylki import PodsumowanieWysylki

    w = PodsumowanieWysylki()
    qtbot.addWidget(w)
    w.resize(1200, 40)
    w.ustaw((WynikTworzenia("SKU", "Do poprawy", "Brak VAT"),), True)
    w.show()
    assert w.szczegoly.isHidden()
    assert w.sizeHint().height() < 65
    w.rozwin.click()
    assert not w.szczegoly.isHidden() and w.ponow.isVisible()
    w.rozwin.click()
    assert w.szczegoly.isHidden()
