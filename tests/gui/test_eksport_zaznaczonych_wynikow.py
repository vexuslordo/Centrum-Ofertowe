import csv

import pytest
from PySide6.QtWidgets import QFileDialog, QWidget

from vexlab.adaptery.raport_wysylki_csv import RaportWysylkiCSV
from vexlab.gui.szczegoly_wysylki import SzczegolyWysylki
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.przypadki_uzycia.raport_wysylki import EksportujWynikiSzkicow, KontekstRaportu
from vexlab.rdzen.kontrakty import BladTechniczny


@pytest.mark.parametrize("istnieje", [False, True])
def test_eksport_wybranego_wyniku_w_tle(qtbot, monkeypatch, tmp_path, istnieje):
    root = QWidget()
    qtbot.addWidget(root)
    jobs, actions = [], []
    d = SzczegolyWysylki(
        root,
        (
            WynikTworzenia("A", "Odrzucono", "Powód A", "100"),
            WynikTworzenia("B", "Wymaga sprawdzenia", "Powód B", "101"),
        ),
        "Konto testowe",
        actions.append,
        actions.append,
        True,
        raport_csv=EksportujWynikiSzkicow(RaportWysylkiCSV()),
        kontekst_raportu=KontekstRaportu("Test", "Sandbox"),
        uruchom=lambda *args: jobs.append(args),
    )
    d.show()
    d.szukaj.setText("101")
    path = tmp_path / "wyniki.csv"
    if istnieje:
        path.write_bytes(b"oryginal")
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **kw: (str(path), ""))
    d.eksport_csv.click()
    assert len(jobs) == 1 and d._eksport_trwa
    assert not d.szukaj.isEnabled() and not d.zamknij.isEnabled()
    d.reject()
    assert d.isVisible()
    function, success, failure = jobs[0]
    try:
        result = function()
    except BladTechniczny as error:
        failure("TECHNICZNY", str(error))
    else:
        success(result)
    assert not d._eksport_trwa and d.eksport_csv.isEnabled()
    assert not actions
    if istnieje:
        assert path.read_bytes() == b"oryginal" and "już istnieje" in d.informacja.text()
    else:
        with path.open(encoding="utf-8-sig", newline="") as source:
            data = list(csv.reader(source, delimiter=";"))
        assert data[1:] == [["Test", "Sandbox", "B", "Wymaga sprawdzenia", "101", "Powód B"]]
    jobs.clear()
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **kw: ("", ""))
    d.eksport_csv.click()
    assert not jobs and not d._eksport_trwa
