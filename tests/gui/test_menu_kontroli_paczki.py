from dataclasses import replace

import pytest
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QContextMenuEvent
from PySide6.QtWidgets import QApplication, QWidget

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.szczegoly_wysylki import SzczegolyWysylki
from vexlab.gui.zaznaczanie_przygotowania import ZaznaczaniePrzygotowania
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia


def przygotuj(qtbot, fixture, n=5):
    offer = fixture[4]
    offers = tuple(replace(offer, sku=f"SKU-{i}") for i in range(n))
    w, jobs = panel(qtbot, fixture, offers)
    w.przygotuj()
    wykonaj(jobs)
    w.wyniki = tuple(
        WynikTworzenia(o.sku, "Wymaga sprawdzenia", "Sprawdź", str(100 + i))
        for i, o in enumerate(offers)
    )
    w._pokaz_wyniki()
    return w, jobs


def punkt(w, row, col=1):
    index = w.tabela.model().index(row, col)
    w.tabela.scrollTo(index)
    return w.tabela.visualRect(index).center()


def menu(w, point, keyboard=False):
    event = QContextMenuEvent(
        QContextMenuEvent.Reason.Keyboard if keyboard else QContextMenuEvent.Reason.Mouse,
        point,
        w.tabela.viewport().mapToGlobal(point),
    )
    QApplication.sendEvent(w.tabela.viewport(), event)


@pytest.mark.parametrize("count", [1, 5, 8])
def test_ppm_zachowuje_dowolny_zestaw_checkboxow_i_sprawdza_tylko_ten_zakres(
    qtbot, nowe_szkice_fixture, monkeypatch, count
):
    w, jobs = przygotuj(qtbot, nowe_szkice_fixture, count * 2 + 1)
    wybor = ZaznaczaniePrzygotowania(w.tabela, w.zaznacz_widoczne)
    selected = tuple(range(0, count * 2, 2))
    w.tabela.clearSelection()
    for row in selected:
        qtbot.mouseClick(
            w.tabela.viewport(), Qt.MouseButton.LeftButton, pos=punkt(w, row, wybor.kolumna)
        )
    assert w.wybrane() == selected
    api_calls = []

    def sprawdz(s, p):
        api_calls.append(p.oferta.sku)
        return WynikTworzenia(p.oferta.sku, "Szkic kompletny", "Potwierdzono", "999")

    monkeypatch.setattr(w.serwis, "sprawdz", sprawdz)
    previous = w.wyniki

    point = punkt(w, selected[-1])
    qtbot.mouseClick(w.tabela.viewport(), Qt.MouseButton.RightButton, pos=point)
    assert w.wybrane() == selected
    menu(w, point)
    m = w.menu_wynikow
    assert w.wybrane() == selected
    action = next(a for a in m.actions() if a.text().startswith("Sprawdź zaznaczone wyniki"))
    assert action.isEnabled() and f"({count})" in action.text()
    action.trigger()
    m.close()
    wykonaj(jobs)
    assert api_calls == [f"SKU-{i}" for i in selected]
    assert all(w.wyniki[i] is previous[i] for i in range(len(previous)) if i not in selected)
    assert "POST" not in nowe_szkice_fixture[1].calls


def akcja(w, prefix):
    m = w.menu_wynikow
    a = next(a for a in m.actions() if a.text().startswith(prefix))
    assert a.isEnabled()
    a.trigger()
    m.close()


def test_ppm_poza_zaznaczeniem_wybiera_tylko_wskazany(qtbot, nowe_szkice_fixture, monkeypatch):
    from PySide6.QtCore import QItemSelectionModel

    w, jobs = przygotuj(qtbot, nowe_szkice_fixture)
    w.zaznacz_widoczne()
    w.tabela.selectionModel().select(
        w.tabela.model().index(4, 0),
        QItemSelectionModel.SelectionFlag.Deselect | QItemSelectionModel.SelectionFlag.Rows,
    )
    calls = []
    monkeypatch.setattr(w, "sprawdz_z_raportu", calls.append)
    point = punkt(w, 4)
    qtbot.mouseClick(w.tabela.viewport(), Qt.MouseButton.RightButton, pos=point)
    menu(w, point)
    akcja(w, "Sprawdź zaznaczone")
    assert w.wybrane() == (4,) and calls == [(4,)]


def test_puste_miejsce_i_brak_wyboru_nigdy_nie_otwieraja_calej_paczki(qtbot, nowe_szkice_fixture):
    w, jobs = przygotuj(qtbot, nowe_szkice_fixture, 1)
    w.tabela.selectRow(0)
    menu(w, QPoint(10, w.tabela.viewport().height() - 2))
    assert not w.wybrane()
    menu(w, QPoint(0, 0), keyboard=True)
    assert getattr(w, "menu_wynikow", None) is None
    assert len(jobs) == 1


def test_menu_klawiatury_zachowuje_zestaw_i_blokada_ma_ten_sam_zakres(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    w, jobs = przygotuj(qtbot, nowe_szkice_fixture)
    w.zaznacz_widoczne()
    calls = []
    monkeypatch.setattr(w, "sprawdz_blokade", lambda *, zakres: calls.append(zakres))
    menu(w, QPoint(-1, -1), keyboard=True)
    akcja(w, "Sprawdź blokadę")
    assert calls == [tuple(range(5))] and w.wybrane() == tuple(range(5))


def test_w_trakcie_pracy_menu_nie_zleca_nastepnych_operacji(qtbot, nowe_szkice_fixture):
    w, jobs = przygotuj(qtbot, nowe_szkice_fixture)
    w.tabela.selectRow(0)
    w.trwa = True
    menu(w, punkt(w, 0))
    assert all(not a.isEnabled() for a in w.menu_wynikow.actions() if not a.isSeparator())
    w.menu_wynikow.close()
    assert len(jobs) == 1


def test_szczegoly_z_menu_maja_niezmienny_zakres_we_wszystkich_filtrach(qtbot):
    root = QWidget()
    qtbot.addWidget(root)
    results = tuple(
        WynikTworzenia(f"SKU-{i}", "Wymaga sprawdzenia", "Sprawdź", str(100 + i)) for i in range(6)
    )
    d = SzczegolyWysylki(
        root, results, "Test", lambda i: None, lambda r: None, False, zakres=frozenset({1, 4})
    )
    d.show()
    for i in (0, 1, 2):
        d.filtr.setCurrentIndex(i)
        assert d.widoczne == [1, 4]
        d.zaznacz.click()
        assert d.wybrane() == (1, 4)
    assert "2 z 2" in d.opis.text()


def test_menu_zapamietuje_zakres_nie_rozszerza_go_po_zmianie_wyboru(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    w, jobs = przygotuj(qtbot, nowe_szkice_fixture)
    w.tabela.selectRow(1)
    calls = []
    monkeypatch.setattr(w, "sprawdz_z_raportu", calls.append)
    menu(w, punkt(w, 1))
    w.zaznacz_widoczne()
    akcja(w, "Sprawdź zaznaczone")
    assert calls == [(1,)]


def test_opcja_szczegolow_przekazuje_tylko_zaznaczone_indeksy(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    from PySide6.QtCore import QItemSelectionModel

    w, jobs = przygotuj(qtbot, nowe_szkice_fixture)
    w.tabela.selectRow(1)
    w.tabela.selectionModel().select(
        w.tabela.model().index(3, 0),
        QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows,
    )
    calls = []
    monkeypatch.setattr(w, "pokaz_szczegoly", lambda *, zakres: calls.append(zakres))
    menu(w, punkt(w, 3))
    akcja(w, "Szczegóły zaznaczonych")
    assert calls == [(1, 3)]
