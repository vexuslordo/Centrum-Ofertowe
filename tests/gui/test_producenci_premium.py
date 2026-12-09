from uuid import UUID

import pytest
from PySide6.QtWidgets import QWidget

from vexlab.adaptery.katalog_sqlite import KatalogSQLite
from vexlab.gui.kafelek_kpi import KafelekKPI
from vexlab.gui.producenci import StronaProducentow
from vexlab.przypadki_uzycia.katalog import DaneProduktu, KatalogProduktow
from vexlab.przypadki_uzycia.producenci import DaneProducenta, RejestrProducentow


@pytest.fixture
def panel(qtbot, tmp_path):
    repo = KatalogSQLite(tmp_path / "test.sqlite3")
    service = RejestrProducentow(repo)
    root = QWidget()
    qtbot.addWidget(root)
    jobs = []
    w = StronaProducentow(service, lambda *a: jobs.append(a), root)
    root.resize(1366, 768)
    w._test_parent = root
    w.resize(1320, 720)
    root.show()
    w.show()
    return w, service, KatalogProduktow(repo, repo), jobs


def odczyt(w, jobs):
    w.odswiez()
    praca, gotowe, _ = jobs[-1]
    gotowe(praca())


def test_pusta_baza_i_wspolny_komponent_kpi(panel):
    w, _, _, jobs = panel
    assert all(isinstance(k, KafelekKPI) for k in w.kpi.values())
    assert all(k.liczba.text() == "—" for k in w.kpi.values())
    odczyt(w, jobs)
    assert all(k.liczba.text() == "0" for k in w.kpi.values())
    assert not w.inspector.edytuj.isEnabled()
    assert not w.inspector.dokumenty.isEnabled()


def test_rzeczywiste_liczniki_karty_filtry_i_nawigacja_po_id(panel, qtbot):
    w, service, katalog, jobs = panel
    a = service.dodaj(DaneProducenta("Test A"))
    b = service.dodaj(DaneProducenta("Test B", False))
    katalog.dodaj(DaneProduktu("Pierwszy", "TEST-1", producent_id=a.id))
    katalog.dodaj(DaneProduktu("Drugi", "TEST-2", producent_id=a.id))
    katalog.dodaj(DaneProduktu("Bez producenta", "TEST-3"))
    odczyt(w, jobs)
    assert [w.kpi[k].liczba.text() for k in ("wszyscy", "aktywni", "nieaktywni", "produkty")] == [
        "2",
        "1",
        "1",
        "2",
    ]
    assert w.tabela.horizontalHeader().isHidden()
    assert w.inspector.producent.id == a.id
    assert w.inspector.pola["Powiązane produkty"].text() == "2"
    with qtbot.waitSignal(w.produkty) as signal:
        w.inspector.pokaz.click()
    assert UUID(signal.args[0]) == a.id
    w.stan.setCurrentIndex(2)
    assert w.filtr.rowCount() == 1 and w._dane_karty(0)[0].id == b.id
    w.stan.setCurrentIndex(0)
    w.szukaj.setText("brak dopasowania")
    assert not w.filtr.rowCount() and not w.inspector.pokaz.isEnabled()
    assert w.kpi["wszyscy"].liczba.text() == "2"


def test_spozniony_odczyt_i_blad_nie_zeruja_poprzednich_danych(panel):
    w, service, _, jobs = panel
    service.dodaj(DaneProducenta("Test A"))
    w.odswiez()
    first = jobs[-1]
    service.dodaj(DaneProducenta("Test B"))
    odczyt(w, jobs)
    first[1](([], {}))
    assert w.kpi["wszyscy"].liczba.text() == "2"
    w.odswiez()
    jobs[-1][2]("BAZA", "Błąd odczytu")
    assert "poprzedni odczyt" in w.info.text()
    assert w.kpi["wszyscy"].liczba.text() == "2"


def test_zmiana_motywu_zachowuje_wybor_i_widoczne_akcje(panel):
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QApplication

    from vexlab.gui.design_system import zastosuj_motyw
    from vexlab.przypadki_uzycia.powloka import Motyw

    w, service, _, jobs = panel
    p = service.dodaj(DaneProducenta("Test motywu"))
    odczyt(w, jobs)
    app = QApplication.instance()
    try:
        for motyw in (Motyw.JASNY, Motyw.CIEMNY):
            zastosuj_motyw(app, motyw)
            w.resize(850, 650)
            app.processEvents()
            assert w.inspector.producent.id == p.id
            for button in (w.inspector.edytuj, w.inspector.pokaz):
                assert button.isVisible()
                assert w.rect().contains(button.mapTo(w, QPoint(0, button.height() - 1)))
    finally:
        zastosuj_motyw(app, Motyw.CIEMNY)


def test_zwarty_inspector_kopiuje_pelne_id_i_nie_udaje_dokumentacji(panel):
    from PySide6.QtWidgets import QApplication

    w, service, _, jobs = panel
    p = service.dodaj(DaneProducenta("EVOTECH test"))
    odczyt(w, jobs)
    app = QApplication.instance()
    previous = app.clipboard().text()
    try:
        w.inspector.kopiuj.click()
        assert app.clipboard().text() == str(p.id)
        assert w.inspector.pola["Identyfikator"].text().endswith("…")
        assert str(p.id) in w.inspector.pola["Identyfikator"].toolTip()
        assert w.inspector.logo.text() != "EV"
        for key in ("Kraj", "Dokumenty GPSR"):
            assert w.inspector.pola[key].text() == "—"
        assert p.aktualizacja_utc in w.inspector.pola["Ostatnia aktualizacja"].toolTip()
        assert not w.inspector.dokumenty.isEnabled()
        assert not w.inspector.usun.isEnabled()
        w.inspector.edytuj.click()
        assert w.formularz.producent.id == p.id
        w.formularz.reject()
    finally:
        app.clipboard().setText(previous)
