import csv

import pytest
from PySide6.QtWidgets import QFileDialog, QWidget

from vexlab.adaptery.raport_rabatow_csv import RaportRabatowCSV
from vexlab.gui.rabaty_paczki import KanalRabatu, RabatyPaczki
from vexlab.przypadki_uzycia.rabaty_paczki import CenaDoRabatu
from vexlab.przypadki_uzycia.raport_rabatow import EksportujRaportRabatow
from vexlab.rdzen.kontrakty import BladTechniczny


def dialog(qtbot):
    root = QWidget()
    qtbot.addWidget(root)
    jobs = []
    channels = (
        KanalRabatu(
            "allegro",
            "Allegro",
            (
                CenaDoRabatu(0, "A", "Pierwszy", "100", "PLN"),
                CenaDoRabatu(1, "B", "Drugi", "200", "PLN"),
            ),
            ((1, "Znany szkic"),),
            konto="Test",
            srodowisko="Sandbox",
        ),
        KanalRabatu(
            "presta",
            "PrestaShop",
            (CenaDoRabatu(0, "SKLEP", "Sklepowy", "15.123456", "EUR", 6),),
            konto="https://sklep.example/",
            srodowisko="Sklep #2",
            rodzaj_ceny="netto",
        ),
    )
    d = RabatyPaczki(
        root,
        channels,
        (("Cała paczka", (0, 1)), ("Jeden produkt", (0,))),
        0,
        eksport=EksportujRaportRabatow(RaportRabatowCSV()),
        uruchom=lambda *args: jobs.append(args),
    )
    d._root_test = root
    d.show()
    return d, jobs


@pytest.mark.parametrize("istnieje", [False, True])
def test_eksport_podgladu_nie_zatwierdza_rabatu_i_nie_nadpisuje(
    qtbot, monkeypatch, tmp_path, istnieje
):
    d, jobs = dialog(qtbot)
    d.procent.setValue(10)
    path = tmp_path / "rabaty.csv"
    if istnieje:
        path.write_bytes(b"oryginal")
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **kw: (str(path), ""))
    d.eksport_csv.click()
    assert len(jobs) == 1
    if not istnieje:
        assert not path.exists()
    assert d._eksport_trwa and not d.zastosuj.isEnabled() and not d.kanal.isEnabled()
    d._zapisz()
    d.reject()
    assert d.isVisible() and not d.wynik
    function, success, failure = jobs[-1]
    try:
        result = function()
    except BladTechniczny as exc:
        failure("TECHNICZNY", str(exc))
    else:
        success(result)
    assert not d.wynik and not d._eksport_trwa and d.zastosuj.isEnabled()
    if istnieje:
        assert path.read_bytes() == b"oryginal" and "już istnieje" in d.info.text()
    else:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.reader(handle, delimiter=";"))
        assert rows[1][:7] == ["Test", "Sandbox", "allegro", "brutto", "Cała paczka", "1", "A"]
        assert rows[1][8:13] == ["100", "10.00", "90.00", "PLN", "Podgląd"]
        assert rows[2][10] == "" and rows[2][-2:] == ["Pominięto", "Znany szkic"]
        assert "nie zatwierdza" in d.info.text()
    jobs.clear()
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **kw: ("", ""))
    d.eksport_csv.click()
    assert not jobs and not d.wynik


def test_zmiana_kanalu_i_zakresu_odswieza_niezmienny_raport(qtbot):
    d, jobs = dialog(qtbot)
    original = d._raport
    d.zakres.setCurrentIndex(1)
    d.kanal.setCurrentIndex(1)
    d.procent.setValue(10)
    current = d._raport
    assert len(original.wiersze) == 2
    assert current.kanal == "presta" and current.rodzaj_ceny == "netto"
    assert current.konto == "https://sklep.example/"
    assert current.srodowisko == "Sklep #2" and current.zakres == "Jeden produkt"
    assert len(current.wiersze) == 1 and current.wiersze[0].cena == "13.611110"
    assert current.wiersze[0].sku == "SKLEP" and not jobs and not d.wynik


def test_eksport_z_rzeczywistej_paczki_nie_zmienia_cen_i_nie_wysyla(
    qtbot, nowe_szkice_fixture, monkeypatch, tmp_path
):
    from PySide6.QtWidgets import QDialog

    from tests.gui.test_nowe_szkice_allegro import panel
    from vexlab.gui.rabaty_paczki import RabatyPaczki

    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.raport_rabatow = EksportujRaportRabatow(RaportRabatowCSV())
    source, before, calls = w.oferty, dict(w.ustawienia), list(nowe_szkice_fixture[1].calls)
    path = tmp_path / "paczka.csv"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **kw: (str(path), ""))

    def edit(d):
        d.procent.setValue(10)
        d.eksport_csv.click()
        assert not w.trwa and not d.wynik
        function, success, failure = jobs[-1]
        success(function())
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(RabatyPaczki, "exec", edit)
    w.rabat_przycisk.click()
    assert w.ustawienia == before and w.oferty is source
    assert not w.rabaty.rabaty["allegro"] and not w.plany
    assert nowe_szkice_fixture[1].calls == calls
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle, delimiter=";"))
    assert rows[1][0] == w.sesja.konto.login
    assert rows[1][1] == w.sesja.srodowisko.value
    assert rows[1][6] == source[0].sku and rows[1][9] == "10.00"
