from dataclasses import replace

from PySide6.QtWidgets import QDialog

from tests.gui.test_kanaly_przygotowania import panel as panel_kanalow
from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.podglad_wysylki import PodgladWysylki, podglad_planow
from vexlab.gui.rabaty_paczki import RabatyPaczki
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.przypadki_uzycia.szkice_presta import WynikPresta


def test_podglad_uzywa_ceny_po_rabacie_z_przygotowanego_planu(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    w, jobs = panel(qtbot, nowe_szkice_fixture)

    def discount(d):
        d.procent.setValue(10)
        d.zastosuj.click()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(RabatyPaczki, "exec", discount)
    w.rabaty.otworz()
    pending = podglad_planow(w)
    assert len(pending) == 1 and not pending[0].objeta and pending[0].cena == ""
    w.przygotuj()
    wykonaj(jobs)
    count, before = len(jobs), list(nowe_szkice_fixture[1].calls)
    rows = podglad_planow(w)
    assert rows[0].cena == w.plany[0].ustawienia.cena == "111.06"
    assert rows[0].rabat == "10.00%" and rows[0].rodzaj_ceny == "brutto"
    assert rows[0].objeta and rows[0].stan == "Do wysłania"
    assert rows[0].ilosc == str(w.plany[0].ustawienia.ilosc)
    assert len(jobs) == count and nowe_szkice_fixture[1].calls == before
    assert "POST" not in before
    monkeypatch.setattr(w, "katalog_uzytkownika", object())
    w.zapis_lokalny.blockSignals(True)
    w.zapis_lokalny.setChecked(True)
    w.zapis_lokalny.blockSignals(False)
    blocked = podglad_planow(w)
    assert not blocked[0].objeta and "producenta lokalnego" in blocked[0].uwagi
    assert len(jobs) == count and nowe_szkice_fixture[1].calls == before


def test_osobne_dane_kanalow_i_obsluga_istniejacego_wyniku(qtbot, nowe_szkice_fixture):
    w, c, service, config, jobs = panel_kanalow(qtbot, nowe_szkice_fixture)
    c.plany[0] = replace(c.plany[0], netto="12.345678", waluta="EUR", ilosc=7)
    before_a, before_p, count = w.plany, dict(c.plany), len(jobs)
    rows = podglad_planow(w)
    assert len(rows) == 2
    a, p = rows
    assert a.kanal == "Allegro" and a.konto == w.sesja.konto.login
    assert a.rodzaj_ceny == "brutto" and a.waluta == "PLN" and a.objeta
    assert p.sku == "SKLEP-1" and p.cena == "12.345678" and p.ilosc == "7"
    assert p.rodzaj_ceny == "netto" and p.waluta == "EUR" and p.konto == config.adres
    assert p.srodowisko == "Sklep #" + config.sklep and p.objeta
    c.wyniki[0] = WynikPresta("SKLEP-1", "Sprawdź wynik", "Nie ponawiaj", "777")
    uncertain = podglad_planow(w)[1]
    assert uncertain.stan == "Obsługa wyniku" and "777" in uncertain.uwagi
    c.wyniki[0] = replace(c.wyniki[0], stan="Nieaktywne")
    skipped = podglad_planow(w)[1]
    assert not skipped.objeta and "Nieaktywne" in skipped.uwagi
    assert w.plany is before_a and c.plany == before_p and len(jobs) == count
    assert not service.calls


def test_wyszukiwanie_i_filtr_podgladu_nie_zmienia_zakresu_paczki(qtbot, nowe_szkice_fixture):
    o = nowe_szkice_fixture[4]
    w, jobs = panel(qtbot, nowe_szkice_fixture, (o, replace(o, sku="DRUGI")))
    w.przygotuj()
    wykonaj(jobs)
    w.wyniki = (
        WynikTworzenia(o.sku, "Utworzono szkic", "Znany szkic", "123"),
        WynikTworzenia("DRUGI", "Gotowa do utworzenia", ""),
    )
    w.zaznacz_widoczne()
    selection, results, plans, count = w.wybrane(), w.wyniki, w.plany, len(jobs)
    data = podglad_planow(w)
    d = PodgladWysylki(w, data)
    d.show()
    assert not data[0].objeta and "123" in data[0].uwagi
    d.szukaj.setText("DRUGI")
    assert d.tabela.isRowHidden(0) and not d.tabela.isRowHidden(1)
    assert "DRUGI" in d.szczegoly.toPlainText() and d.szczegoly.isReadOnly()
    d.szukaj.clear()
    d.filtr.setCurrentIndex(2)
    assert not d.tabela.isRowHidden(0) and d.tabela.isRowHidden(1)
    assert "123" in d.szczegoly.toPlainText()
    d.szukaj.setText("brak dopasowania")
    assert not d.szczegoly.toPlainText()
    d.reject()
    assert w.wybrane() == selection and w.wyniki is results and w.plany is plans
    assert len(jobs) == count


def test_przycisk_otwiera_tylko_podglad_i_respektuje_sesje(qtbot, nowe_szkice_fixture, monkeypatch):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    opened = []
    monkeypatch.setattr(
        PodgladWysylki, "exec", lambda d: opened.append(d.pozycje) or QDialog.DialogCode.Rejected
    )
    w.podglad_wysylki_przycisk.click()
    assert len(opened) == 1 and not jobs
    w.trwa = True
    w.pokaz_podglad_wysylki()
    w.trwa = False
    w.zmiana_sesji()
    w.pokaz_podglad_wysylki()
    assert len(opened) == 1 and not jobs


def test_kontrola_pokazuje_dane_i_prawdziwe_bledy_planu(qtbot, nowe_szkice_fixture):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.przygotuj()
    wykonaj(jobs)
    p = w.plany[0]
    w.plany = (replace(p, bledy=("Brak zdjęć", "Uzupełnij GPSR")),)
    row = podglad_planow(w)[0]
    assert not row.objeta
    assert "Brak zdjęć" in row.uwagi and "Uzupełnij GPSR" in row.uwagi
    assert "SKU / sygnatura: " + p.oferta.sku in row.uwagi
    assert "EAN: " + p.oferta.ean in row.uwagi
    assert "Kategoria Allegro: " + p.produkt.kategoria in row.uwagi
    assert "walidacja szkicu bez błędów" not in row.uwagi
    assert "POST" not in nowe_szkice_fixture[1].calls
