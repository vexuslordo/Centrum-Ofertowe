from dataclasses import replace

import pytest
from PySide6.QtCore import QDateTime, Qt

from tests.gui.test_wiadomosci_allegro import okno, zakoncz
from tests.integration.test_wiadomosci_allegro import watek, wiadomosc
from vexlab.przypadki_uzycia.wiadomosci_allegro import WatekAllegro


def data_dni(ile):
    return QDateTime.currentDateTimeUtc().addDays(-ile).addSecs(-60).toString(Qt.DateFormat.ISODate)


def test_wybor_jest_przy_liscie_i_ma_wszystkie_zakresy(qtbot):
    d, _, jobs, _ = okno(qtbot)
    w = d.panel
    zakoncz(jobs)
    assert w.okres.parentWidget() is w.lewy
    assert w.okres.isVisible()
    assert [w.okres.itemData(i) for i in range(w.okres.count())] == [0, 1, 3, 5, 7, 10, 30, 90]
    assert "24 h" in w.okres.itemText(w.okres.findData(1))
    assert "wczytane rozmowy" in w.okres.toolTip()


@pytest.mark.parametrize("dni", [1, 3, 5, 7, 10, 30, 90])
def test_granice_ostatniej_aktywnosci_i_strefa_czasowa(qtbot, dni):
    d, _, jobs, _ = okno(qtbot)
    w = d.panel
    zakoncz(jobs)
    w.okres.setCurrentIndex(w.okres.findData(dni))
    w._zakres_teraz = QDateTime.fromString("2026-12-01T12:00:00Z", Qt.DateFormat.ISODate)
    dolna = w._zakres_teraz.addDays(-dni)
    row = WatekAllegro("test", "Test", False, dolna.toString(Qt.DateFormat.ISODate))
    assert w._w_zakresie(row)
    assert not w._w_zakresie(
        replace(row, ostatnia=dolna.addSecs(-1).toString(Qt.DateFormat.ISODate))
    )
    assert w._w_zakresie(replace(row, ostatnia="2026-12-01T13:00:00+01:00"))
    assert not w._w_zakresie(replace(row, ostatnia="2026-12-01T12:00:01Z"))
    assert not w._w_zakresie(replace(row, ostatnia=""))


def test_liczniki_respektuja_daty_ale_nie_podaja_fikcyjnej_liczby_calej_skrzynki(qtbot):
    d, t, jobs, _ = okno(qtbot)
    w = d.panel
    t.payload["threads"] = [
        dict(watek("recent"), lastMessageDateTime=data_dni(0)),
        dict(watek("old"), lastMessageDateTime=data_dni(6), read=True),
    ]
    zakoncz(jobs)
    before = len(t.calls)
    w.okres.setCurrentIndex(w.okres.findData(1))
    assert w.lista.count() == 1 and w.strona_rozmow.text() == "Rozmowy · 1"
    assert w.kpi["rozmowy"].liczba.text() == "1"
    assert w.kpi["nieprzeczytane"].liczba.text() == "1"
    assert w.filtry["wszystkie"].text() == "Wszystkie  1"
    assert "Wczytane" in w.kpi["rozmowy"].tytul.text()
    w.filtr.setText("brak dopasowania")
    assert not w.lista.count() and w.kpi["rozmowy"].liczba.text() == "1"
    assert not jobs and len(t.calls) == before
    w.filtr.clear()
    w.okres.setCurrentIndex(w.okres.findData(7))
    assert w.lista.count() == 2 and w.kpi["rozmowy"].liczba.text() == "2"


def test_doladowanie_i_zmiana_okresu_w_trakcie_odczytu_stosuje_biezacy_zakres(qtbot):
    d, t, jobs, _ = okno(qtbot)
    w = d.panel
    t.payload["threads"] = [
        dict(watek(f"thread-{i}"), lastMessageDateTime=data_dni(0)) for i in range(20)
    ]
    zakoncz(jobs)
    w.okres.setCurrentIndex(w.okres.findData(1))
    w._doladuj_liste()
    assert len(jobs) == 1
    w.okres.setCurrentIndex(w.okres.findData(3))
    assert len(jobs) == 1
    t.payload = {
        "threads": [
            dict(watek("two-days"), lastMessageDateTime=data_dni(2)),
            dict(watek("old"), lastMessageDateTime=data_dni(20)),
        ],
        "offset": 20,
        "limit": 20,
    }
    zakoncz(jobs)
    assert len(w._wczytane) == 22 and w.lista.count() == 21
    assert w.kpi["rozmowy"].liczba.text() == "21"
    assert not w._ma_wiecej
    w.okres.setCurrentIndex(w.okres.findData(1))
    assert w.lista.count() == 20
    w.okres.setCurrentIndex(w.okres.findData(0))
    assert w.lista.count() == 22 and not jobs
    assert all(call[0] == "GET" for call in t.calls)


def test_zmiana_okresu_zachowuje_szkic_w_ram_i_odrzuca_stary_odczyt_rozmowy(qtbot):
    d, t, jobs, _ = okno(qtbot)
    w = d.panel
    t.payload["threads"][0]["lastMessageDateTime"] = data_dni(20)
    zakoncz(jobs)
    w.lista.setCurrentRow(0)
    t.payload = {"messages": [wiadomosc()], "offset": 0, "limit": 20}
    zakoncz(jobs)
    w.edytor.odpowiedz.setPlainText("Szkic do zachowania")
    szkic = w._robocze["thread-1"]
    w.pobierz_wiadomosci(0)
    fn, callback, _ = jobs.pop(0)
    result = fn()
    w.okres.setCurrentIndex(w.okres.findData(1))
    callback(result)
    assert not w._wybrany and not w.tresc.toPlainText()
    assert w._robocze["thread-1"] == szkic
    assert "wybranego okresu" in w.pusto.text()
    w.okres.setCurrentIndex(w.okres.findData(0))
    w.lista.setCurrentRow(0)
    assert w.edytor.odpowiedz.toPlainText() == "Szkic do zachowania"
    d.reject()
