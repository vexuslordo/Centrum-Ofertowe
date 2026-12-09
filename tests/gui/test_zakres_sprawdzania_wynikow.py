from dataclasses import replace

from PySide6.QtWidgets import QWidget

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.szczegoly_wysylki import SzczegolyWysylki
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia


def przygotuj(qtbot, fixture):
    offer = fixture[4]
    offers = tuple(replace(offer, sku=f"SKU-{i}") for i in range(4))
    w, jobs = panel(qtbot, fixture, offers)
    w.przygotuj()
    wykonaj(jobs)
    w.wyniki = (
        WynikTworzenia(offers[0].sku, "Utworzono szkic", "Potwierdzone", "100"),
        WynikTworzenia(offers[1].sku, "Wymaga sprawdzenia", "Sprawdź", "101"),
        WynikTworzenia(offers[2].sku, "Odrzucono", "Popraw dane"),
        WynikTworzenia(offers[3].sku, "Wynik nieznany", "Brak odpowiedzi", "103"),
    )
    w._pokaz_wyniki()
    w.zaznacz_widoczne()
    return w, jobs


def test_przycisk_odczytuje_tylko_pozycje_z_licznika(qtbot, nowe_szkice_fixture, monkeypatch):
    w, jobs = przygotuj(qtbot, nowe_szkice_fixture)
    original = w.wyniki
    calls = []

    def sprawdz(s, plan):
        calls.append(plan.oferta.sku)
        return WynikTworzenia(plan.oferta.sku, "Szkic kompletny", "Odczytano", "999")

    monkeypatch.setattr(w.serwis, "sprawdz", sprawdz)
    assert w.wynik_przycisk.text() == "Sprawdź wyniki (2)"
    before = len(jobs)
    w.wynik_przycisk.click()
    assert len(jobs) == before + 1
    wykonaj(jobs)
    assert calls == ["SKU-1", "SKU-3"]
    assert w.wyniki[0] is original[0] and w.wyniki[2] is original[2]
    assert "POST" not in nowe_szkice_fixture[1].calls
    assert "2 z 2" in w.podsumowanie.text()


def test_wybor_i_filtry_nie_rozszerzaja_zakresu(qtbot, nowe_szkice_fixture, monkeypatch):
    w, jobs = przygotuj(qtbot, nowe_szkice_fixture)
    calls = []
    monkeypatch.setattr(w, "sprawdz_z_raportu", calls.append)
    w.tabela.clearSelection()
    w.tabela.selectRow(1)
    w.sprawdz_wymagajace()
    assert calls == [(1,)]
    w.tabela.selectRow(0)
    w.sprawdz_wymagajace()
    assert calls == [(1,)]
    w.tabela.clearSelection()
    w.tabela.setRowHidden(3, True)
    w.sprawdz_wymagajace()
    assert calls == [(1,), (1,)]
    w.trwa = True
    w.sprawdz_wymagajace()
    assert len(calls) == 2


def test_raport_domyslnie_pokazuje_tylko_do_sprawdzenia(qtbot):
    root = QWidget()
    qtbot.addWidget(root)
    rows = (
        WynikTworzenia("OK", "Szkic kompletny", "Jest", "100"),
        WynikTworzenia("CHECK", "Wymaga sprawdzenia", "Sprawdź", "101"),
        WynikTworzenia("ERR", "Odrzucono", "Popraw"),
        WynikTworzenia("NEW", "Gotowa do utworzenia", "Gotowa"),
    )
    calls = []
    d = SzczegolyWysylki(
        root,
        rows,
        "Test",
        lambda i: None,
        lambda r: None,
        False,
        sprawdz=calls.append,
        do_sprawdzenia=frozenset(range(4)),
    )
    d.show()
    assert d.widoczne == [1]
    d.zaznacz.click()
    d.sprawdz.click()
    assert calls == [(1,)]
    d.show()
    d.filtr.setCurrentIndex(2)
    assert d.widoczne == [1, 2]
    d.filtr.setCurrentIndex(1)
    assert d.widoczne == [0, 1, 2, 3]


def test_przycisk_allegro_nie_sprawdza_przy_okazji_presta(qtbot, nowe_szkice_fixture, monkeypatch):
    from tests.gui import test_kanaly_przygotowania as kanaly

    w, c, presta, _, jobs = kanaly.panel(qtbot, nowe_szkice_fixture)
    service, api = nowe_szkice_fixture[:2]
    result = service.utworz(w.sesja, w.plany[0], lambda: False)
    w.wyniki = (replace(result, stan="Wymaga sprawdzenia"),)
    w._pokaz_wyniki()
    c.allegro.setChecked(True)
    c.presta.setChecked(True)
    api.calls.clear()
    monkeypatch.setattr(
        c, "wyslij", lambda *a: (_ for _ in ()).throw(AssertionError("Nie wysyłaj kanałów"))
    )
    w.wynik_przycisk.click()
    kanaly.wykonaj(jobs)
    assert api.calls == ["GET"] and not presta.calls
    assert w.wyniki[0].stan == "Utworzono szkic"
