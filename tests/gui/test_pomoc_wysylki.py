from dataclasses import replace

import pytest
from PySide6.QtWidgets import QLabel, QMessageBox

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.pomoc_wysylki_allegro import pomoc_wysylki
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia


@pytest.mark.parametrize(
    "stan, ident",
    [
        ("Wynik nieznany", ""),
        ("Wymaga sprawdzenia", ""),
        ("Przetwarzanie", ""),
        ("Odrzucono", "123"),
        ("Utworzono szkic", "123"),
        ("Szkic do poprawy", "123"),
        ("Już na Allegro", "123"),
    ],
)
def test_niepewny_lub_utworzony_wynik_nie_zacheca_do_ponownego_tworzenia(stan, ident):
    result = pomoc_wysylki(WynikTworzenia("SKU", stan, "Brak parametru EAN; HTTP 403", ident))
    assert result.akcja not in {"popraw", "utworz", "sprawdz"}
    assert "ponownie" in result.kroki or "drugi raz" in result.kroki


@pytest.mark.parametrize(
    "powod, fragment",
    [
        ("Uzupełnij GPSR, dostawę i warunki", "GPSR, dostawa"),
        ("Tytuł: 12–75 znaków", "Edytuj dane"),
        ("Uzupełnij dodatnią cenę brutto", "Edytuj dane"),
        ("Brak EAN: wybierz produkt z Katalogu Allegro", "Wybierz produkt Allegro"),
        ("Wymagane 1–16 zdjęć", "dane źródłowej"),
        ("Brak opisu oferty", "dane źródłowej"),
        ("Wymagany parametr: kolor", "Parametry produktu"),
    ],
)
def test_wskazowka_odsyla_do_rzeczywistego_miejsca_poprawki(powod, fragment):
    help = pomoc_wysylki(WynikTworzenia("SKU", "Do poprawy", powod))
    assert fragment in help.kroki and help.powod == powod
    assert "Sprawdź paczkę" in help.kroki


def test_pelny_powod_i_wskazowka_widoczne_bez_otwierania_raportu(qtbot, nowe_szkice_fixture):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    long = "Pełny powód z Allegro " + "0123456789" * 400
    w.wyniki = (WynikTworzenia(w.oferty[0].sku, "Odrzucono", long),)
    before = len(jobs)
    w._pokaz_wyniki()
    assert w.pomoc_wysylki.tresc.toPlainText() == long
    assert "Popraw wybrane" in w.pomoc_wysylki.kroki.toPlainText()
    assert long in w.tabela.item(0, 4).toolTip()
    assert len(jobs) == before


def test_rekomendowana_poprawka_wybiera_wlasciwy_wiersz(qtbot, nowe_szkice_fixture, monkeypatch):
    *_, offer, _ = nowe_szkice_fixture
    w, jobs = panel(qtbot, nowe_szkice_fixture, (offer, replace(offer, sku="DRUGI")))
    w.wyniki = (
        WynikTworzenia(offer.sku, "Utworzono szkic", "Zapisano", "123"),
        WynikTworzenia("DRUGI", "Odrzucono", "Brak parametru koloru"),
    )
    w._pokaz_wyniki()
    assert w._wiersz_pomocy == 1
    calls = []
    monkeypatch.setattr(w, "popraw_wybrane", lambda: calls.append(w.wybrane()))
    w.pomoc_wysylki.przycisk.click()
    assert calls == [(1,)]
    assert not jobs


def test_gotowa_nie_oznacza_wyslana_a_przycisk_zachowuje_potwierdzenie(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.przygotuj()
    wykonaj(jobs)
    text = " ".join(label.text() for label in w.tabela.cellWidget(0, 4).findChildren(QLabel))
    assert "Jeszcze nie wysłano" in text
    asked = []

    def odmow(*args, **kwargs):
        asked.append(True)
        return QMessageBox.StandardButton.No

    monkeypatch.setattr("vexlab.gui.nowe_szkice_allegro.potwierdz_szkice", odmow)
    before = len(jobs)
    w.pomoc_wysylki.przycisk.click()
    assert asked and len(jobs) == before
    assert not w.wyniki[0].ident


def test_blad_calej_operacji_nie_zostawia_pozornej_gotowosci(qtbot, nowe_szkice_fixture):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.przygotuj()
    jobs[-1][2]("ODCZYT", "Brak dostępu do danych Allegro")
    assert "Brak dostępu" in w.pomoc_wysylki.tresc.toPlainText()
    assert "Nie udało się" in w.pomoc_wysylki.tytul.text()
    assert w.pomoc_wysylki.przycisk.text() == "Sprawdź paczkę"
    w.przygotuj()
    assert not w._blad_operacji
    assert not w.pomoc_wysylki.przycisk.isVisible()


def test_nieaktualna_sesja_nie_pozwala_uruchomic_akcji_pomocy(qtbot, nowe_szkice_fixture):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.przygotuj()
    wykonaj(jobs)
    before = len(jobs)
    w.zmiana_sesji()
    assert not w.pomoc_wysylki.przycisk.isVisible()
    w._akcja_pomocy("utworz")
    assert len(jobs) == before
    assert "konto" in w.pomoc_wysylki.kroki.toPlainText()


def test_przy_braku_wyboru_panel_pokazuje_blad_przed_gotowa_oferta(qtbot, nowe_szkice_fixture):
    *_, offer, _ = nowe_szkice_fixture
    w, _ = panel(qtbot, nowe_szkice_fixture, (offer, replace(offer, sku="BLAD")))
    w.wyniki = (
        WynikTworzenia(offer.sku, "Gotowa do utworzenia", "Gotowa"),
        WynikTworzenia("BLAD", "Do poprawy", "Brak poprawnej ceny"),
    )
    w._pokaz_wyniki()
    assert w._wiersz_pomocy == 1
    assert "BLAD" in w.pomoc_wysylki.tytul.text()


def test_gotowa_oferta_wskazuje_brak_producenta_lokalnego(qtbot, nowe_szkice_fixture):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.przygotuj()
    wykonaj(jobs)
    w.katalog_uzytkownika = object()  # Tylko obecność wymagania w UI, bez operacji katalogu.
    w.zapis_lokalny.setChecked(True)
    w._odswiez_pomoc()
    assert "Producent lokalny" in w.pomoc_wysylki.kroki.toPlainText()
    assert "producenta lokalnego" in w.pomoc_wysylki.przycisk.text()
    before = len(jobs)
    w.pomoc_wysylki.przycisk.click()
    assert len(jobs) == before
    w.producent_lokalny.setEditText("Producent użytkownika")
    assert w.pomoc_wysylki.przycisk.text() == "Utwórz szkic…"


def test_poprawka_z_panelu_zachowuje_wybor_wielu_ofert(qtbot, nowe_szkice_fixture, monkeypatch):
    *_, offer, _ = nowe_szkice_fixture
    w, _ = panel(qtbot, nowe_szkice_fixture, (offer, replace(offer, sku="DRUGI")))
    w.wyniki = tuple(WynikTworzenia(o.sku, "Odrzucono", "Brak parametru") for o in w.oferty)
    w._pokaz_wyniki()
    w.tabela.selectAll()
    calls = []
    monkeypatch.setattr(w, "popraw_wybrane", lambda: calls.append(w.wybrane()))
    w.pomoc_wysylki.przycisk.click()
    assert calls == [(0, 1)]


def test_podczas_operacji_i_po_bledzie_nie_twiedzimy_ze_nic_nie_wyslano(qtbot, nowe_szkice_fixture):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.przygotuj()
    wykonaj(jobs)
    label = w.tabela.cellWidget(0, 4).findChild(QLabel, "opisGotowosci")
    assert "Jeszcze nie wysłano" in label.text()
    w._zadanie(lambda: None, lambda _: None)
    assert "Trwa operacja" in label.text() and "Jeszcze nie wysłano" not in label.text()
    jobs[-1][2]("SIEC", "Utracono połączenie")
    assert "Sprawdź wynik" in label.text() and "Jeszcze nie wysłano" not in label.text()


def test_odczytany_szkic_z_roznica_tresci_nie_jest_opisywany_jako_nieznany():
    result = WynikTworzenia("SKU", "Wymaga sprawdzenia", "Do porównania: tytuł", "123", True)
    help = pomoc_wysylki(result)
    assert help.tytul == "Szkic istnieje — porównaj dane"
    assert "Nie twórz" in help.kroki


def test_blad_lokalny_ma_wlasciwa_wskazowke_ale_id_i_unknown_nadal_chronione():
    powod = "Nie wysłano: Błąd zapisu katalogu lokalnego: Brak miejsca na dysku."
    pomoc = pomoc_wysylki(WynikTworzenia("TEST", "Wstrzymano", powod))
    assert pomoc.akcja == "zapis_lokalny" and "odznacz" in pomoc.kroki
    for stan, ident in [("Wynik nieznany", ""), ("Wstrzymano", "123")]:
        pomoc = pomoc_wysylki(WynikTworzenia("TEST", stan, powod, ident))
        assert pomoc.akcja != "zapis_lokalny"


def test_raport_wyslano_odczytano_jest_pelny_i_nie_uruchamia_zadan(qtbot, nowe_szkice_fixture):
    from vexlab.przypadki_uzycia.nowe_szkice_allegro import NiepotwierdzonyProduktSzkicu
    from vexlab.przypadki_uzycia.roznice_weryfikacji import porownanie

    w, jobs = panel(qtbot, nowe_szkice_fixture)
    reason = NiepotwierdzonyProduktSzkicu(
        "123",
        "c9e39cae-9cb6-11e9-a2a3-2a2ae2dbcce4",
        (
            porownanie("Nazwa produktu", "Uchwyt EVOTECH Yamaha MT-03", "Uchwyt EVOTECH"),
            porownanie("Parametr produktu 12345 (values)", ["TEST"], ["INNY"]),
        ),
    )
    w.wyniki = (WynikTworzenia(w.oferty[0].sku, "Wymaga sprawdzenia", str(reason), "123", True),)
    before = len(jobs)
    w._pokaz_wyniki()
    assert w.pomoc_wysylki.tresc.toPlainText() == str(reason)
    assert "wysłano" in w.pomoc_wysylki.tresc.toPlainText()
    assert "odczytano" in w.pomoc_wysylki.tresc.toPlainText()
    assert "Szkic istnieje" in w.pomoc_wysylki.tytul.text()
    assert "Nie twórz" in w.pomoc_wysylki.kroki.toPlainText()
    assert len(jobs) == before


@pytest.mark.parametrize(
    "powod,action",
    [
        ("Uzupełnij parametr: Kolor", "parametry"),
        ("Brak producenta GPSR", "gpsr"),
        ("Uzupełnij dostawę", "dostawa"),
        ("Niepoprawna stawka VAT", "vat"),
        ("Wybierz kategorię produktu", "kategoria"),
        ("Uzupełnij dodatnią cenę", "dane"),
    ],
)
def test_jeden_rodzaj_bledu_ma_bezposrednia_akcje(powod, action):
    result = pomoc_wysylki(WynikTworzenia("SKU", "Do poprawy", powod))
    assert result.akcja == action
    protected = pomoc_wysylki(WynikTworzenia("SKU", "Do poprawy", powod, "123"))
    assert protected.akcja == "szczegoly"


def test_bezposrednia_poprawa_dotyczy_jednego_wiersza(qtbot, nowe_szkice_fixture, monkeypatch):
    o = nowe_szkice_fixture[4]
    w, _ = panel(qtbot, nowe_szkice_fixture, (o, replace(o, sku="DRUGI")))
    w.wyniki = tuple(
        WynikTworzenia(x.sku, "Do poprawy", "Uzupełnij parametr: Kolor") for x in w.oferty
    )
    w.zaznacz_widoczne()
    w._wiersz_pomocy = 0
    calls = []
    monkeypatch.setattr(w, "uzupelnij", lambda: calls.append(w.wybrane()))
    w._akcja_pomocy("parametry")
    assert calls == [(0,)]
    w.wyniki = (WynikTworzenia(o.sku, "Wynik nieznany", "Timeout"), w.wyniki[1])
    w._akcja_pomocy("parametry")
    assert calls == [(0,)]


def test_kilka_rodzajow_brakow_zachowuje_pelny_wybor():
    result = pomoc_wysylki(WynikTworzenia("SKU", "Do poprawy", "Uzupełnij GPSR i parametr Kolor"))
    assert result.akcja == "popraw"


def test_wskazany_parametr_dostaje_fokus_bez_zmiany_wartosci(
    qtbot, qapp, nowe_szkice_fixture, monkeypatch
):
    from PySide6.QtWidgets import QComboBox, QDialog

    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.przygotuj()
    wykonaj(jobs)
    w.wyniki = (WynikTworzenia(w.oferty[0].sku, "Do poprawy", "Uzupełnij parametr: Stan"),)
    w._pokaz_wyniki()
    before = dict(w.ustawienia)
    focused = []

    def inspect(d):
        d.show()
        d.activateWindow()
        qapp.processEvents()
        field = next(c for c in d.findChildren(QComboBox) if c.accessibleName() == "Stan")
        qtbot.waitUntil(field.hasFocus)
        focused.append(field.currentData())
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(QDialog, "exec", inspect)
    w._wiersz_pomocy = 0
    w._akcja_pomocy("parametry")
    assert focused and w.ustawienia == before
    assert "POST" not in nowe_szkice_fixture[1].calls


def test_blad_producenta_otwiera_gpsr_i_ustawia_fokus(
    qtbot, qapp, nowe_szkice_fixture, monkeypatch
):
    from PySide6.QtWidgets import QDialog

    from vexlab.gui.ustawienia_sprzedazy_allegro import DaneSprzedazyAllegro

    w, _ = panel(qtbot, nowe_szkice_fixture)
    w.wyniki = (WynikTworzenia(w.oferty[0].sku, "Do poprawy", "Wybierz producenta GPSR"),)
    w._pokaz_wyniki()
    seen = []

    def inspect(d):
        d.show()
        d.activateWindow()
        qapp.processEvents()
        qtbot.waitUntil(d.producent.hasFocus)
        seen.append(d.tabs.currentIndex())
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(DaneSprzedazyAllegro, "exec", inspect)
    w._akcja_pomocy("gpsr")
    assert seen == [0] and "POST" not in nowe_szkice_fixture[1].calls


@pytest.mark.parametrize("stan", ["Do poprawy", "Odrzucono"])
def test_rodzaj_sprzedazy_wskazuje_konkretne_pole_vat(stan):
    help = pomoc_wysylki(WynikTworzenia("SKU", stan, "Wybierz rodzaj sprzedaży z listy Allegro."))
    assert help.akcja == "vat"
    assert "VAT według krajów" in help.kroki
    assert "Rodzaj sprzedaży i zwolnienia" in help.kroki
    assert "23%" in help.kroki
    assert "Pełny powód znajduje się powyżej" not in help.kroki
