"""Producenci na pasku pochodzą wyłącznie z rejestru użytkownika."""

from uuid import uuid4

import pytest
from PySide6.QtWidgets import QScrollArea
from pytestqt.qtbot import QtBot

from vexlab.gui.design_system import zastosuj_motyw
from vexlab.gui.filtry_katalogu import FiltryKatalogu
from vexlab.przypadki_uzycia.powloka import Motyw
from vexlab.przypadki_uzycia.producenci import ProducentDTO


def test_pusty_rejestr_nie_dodaje_marek(qtbot: QtBot) -> None:
    pasek = FiltryKatalogu()
    qtbot.addWidget(pasek)
    assert list(pasek.przyciski) == ["wszyscy"]
    assert [a.text() for a in pasek.menu_producentow.actions()] == [
        "Wszyscy producenci",
        "Bez producenta",
    ]


def test_dodanie_zmiana_i_usuniecie_producenta_odswieza_przyciski(qtbot: QtBot) -> None:
    pasek = FiltryKatalogu()
    qtbot.addWidget(pasek)
    ident = uuid4()
    producent = ProducentDTO(ident, "Moja marka", True, 1)
    pasek.ustaw((producent,), "wszyscy", "", None, None)
    with qtbot.waitSignal(pasek.producent) as sygnal:
        pasek.przyciski[str(ident)].click()
    assert sygnal.args == [str(ident)]
    pasek.ustaw((ProducentDTO(ident, "Nowa nazwa", True, 2),), str(ident), "", None, None)
    assert pasek.przyciski[str(ident)].text() == "Nowa nazwa"
    assert pasek.przyciski[str(ident)].isChecked()
    pasek.ustaw((), "wszyscy", "", None, None)
    assert list(pasek.przyciski) == ["wszyscy"]


def test_nadmiar_producentow_trafia_do_menu(qtbot: QtBot) -> None:
    pasek = FiltryKatalogu()
    qtbot.addWidget(pasek)
    pasek.resize(1300, 44)
    producenci = tuple(ProducentDTO(uuid4(), f"Marka {i}", True, 1) for i in range(7))
    pasek.ustaw(producenci, str(producenci[-1].id), "", None, None)
    assert len(pasek.przyciski) == 6
    assert [a.text() for a in pasek.menu_producentow.actions()][2:] == ["Marka 5", "Marka 6"]
    assert pasek.wiecej.isChecked()
    with qtbot.waitSignal(pasek.producent) as sygnal:
        pasek.menu_producentow.actions()[-1].trigger()
    assert sygnal.args == [str(producenci[-1].id)]


@pytest.mark.parametrize("motyw", [Motyw.CIEMNY, Motyw.JASNY])
def test_producenci_nie_sa_ucinani_i_przechodza_do_menu_po_zwezeniu(qtbot, qapp, motyw):
    zastosuj_motyw(qapp, motyw)
    pasek = FiltryKatalogu()
    qtbot.addWidget(pasek)
    producenci = tuple(ProducentDTO(uuid4(), f"Producent testowy {i}", True, 1) for i in range(7))
    pasek.ustaw(producenci, str(producenci[3].id), "", None, None)
    pasek.show()
    for width in (1300, 760, 500, 420, 1300):
        pasek.resize(width, 100)
        qapp.processEvents()
        assert not pasek.findChildren(QScrollArea)
        for b in (pasek.przycisk_filtrow, pasek.kafelki, pasek.lista):
            b.setFocus()
            qapp.processEvents()
            assert b.width() == b.height() == 36
            assert pasek.narzedzia.rect().contains(b.geometry())
        assert pasek.pasek_producentow.rect().contains(pasek.wiecej.geometry())
        widoczni = set()
        for ident, button in pasek.przyciski.items():
            if ident != "wszyscy" and not button.isHidden():
                assert pasek.pasek_producentow.rect().contains(button.geometry())
                widoczni.add(button.text())
        pozostali = {a.text() for a in pasek.menu_producentow.actions()[2:]}
        assert not widoczni & pozostali
        assert widoczni | pozostali == {p.nazwa for p in producenci}
