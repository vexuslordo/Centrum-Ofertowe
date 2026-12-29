"""Formularze mieszczą się z akcjami w roboczej przestrzeni typowych ekranów."""

import pytest
from PySide6.QtWidgets import QDialogButtonBox, QWidget

from vexlab.gui.design_system import zastosuj_motyw
from vexlab.gui.masowa_paczka_allegro import MasowaPaczkaAllegro
from vexlab.gui.przelicznik_cen_allegro import WyborPrzelicznika
from vexlab.gui.rabaty_paczki import KanalRabatu, RabatyPaczki
from vexlab.gui.vat_allegro import VATAllegro
from vexlab.przypadki_uzycia.powloka import Motyw
from vexlab.przypadki_uzycia.przelicznik_cen_allegro import RegulaKursowa
from vexlab.przypadki_uzycia.vat_allegro import OpcjaVAT, VATKategorii


@pytest.mark.parametrize("motyw", [Motyw.CIEMNY, Motyw.JASNY])
@pytest.mark.parametrize("rozmiar", [(1326, 680), (1496, 776), (1380, 860)])
def test_formularze_i_stopki_bez_przewijania(qtbot, qapp, nowe_szkice_fixture, motyw, rozmiar):
    zastosuj_motyw(qapp, motyw)
    parent = QWidget()
    qtbot.addWidget(parent)
    meta = VATKategorii(
        "123", tuple((k, (OpcjaVAT("23", "23%"),)) for k in ("PL", "CZ", "SK", "HU"))
    )
    jobs = []
    vat = VATAllegro(
        parent,
        "123",
        248,
        None,
        lambda: meta,
        lambda _: None,
        lambda *args: jobs.append(args),
        lambda: True,
        konto="Konto testowe",
    )
    converter = WyborPrzelicznika(
        parent,
        nowe_szkice_fixture[3],
        248,
        None,
        lambda: (RegulaKursowa("1", "Kurs Allegro"),),
        lambda *args: jobs.append(args),
        lambda: True,
    )
    dialogs = (
        vat,
        converter,
        MasowaPaczkaAllegro(parent, ()),
        RabatyPaczki(parent, (KanalRabatu("allegro", "Allegro", ()),), (("Cała paczka", ()),), 0),
    )
    for dialog in dialogs:
        dialog.resize(*rozmiar)
        dialog.show()
        qtbot.waitUntil(lambda: len(jobs) >= 1)
        qapp.processEvents()
        if dialog is vat:
            vat._meta = meta
            vat._pokaz(None)
        qapp.processEvents()
        view = dialog.widok
        qtbot.waitUntil(lambda v=view: v.obszar.verticalScrollBar().maximum() == 0)
        assert view.obszar.horizontalScrollBar().maximum() == 0
        footer = dialog.findChild(QDialogButtonBox)
        assert footer is not None and footer.isVisibleTo(dialog)
        for button in footer.buttons():
            assert dialog.rect().contains(button.mapTo(dialog, button.rect().bottomRight()))
        if dialog is vat:
            assert vat.tabela.verticalScrollBar().maximum() == 0
            assert all(not item.icon().isNull() for item, _ in vat._wiersze.values())
        dialog.close()


def test_wybor_produktu_z_katalogu_ma_ten_sam_uklad(qtbot, nowe_szkice_fixture, monkeypatch):
    from PySide6.QtWidgets import QDialog

    from tests.gui.test_nowe_szkice_allegro import panel
    from vexlab.gui.ustawienia_ofert_premium import WidokUstawienOfert

    window, _ = panel(qtbot, nowe_szkice_fixture)
    window.tabela.selectRow(0)
    before = dict(window.ustawienia)
    opened = []

    def inspect(dialog):
        dialog.resize(1326, 680)
        dialog.show()
        view = dialog.findChild(WidokUstawienOfert)
        assert view is not None
        qtbot.waitUntil(lambda: view.obszar.verticalScrollBar().maximum() == 0)
        footer = dialog.findChild(QDialogButtonBox)
        assert footer is not None and footer.isVisibleTo(dialog)
        assert not footer.button(QDialogButtonBox.StandardButton.Ok).isEnabled()
        opened.append(dialog.windowTitle())
        dialog.reject()
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(QDialog, "exec", inspect)
    window.wybierz_produkt()
    assert opened == ["Wybierz istniejący produkt z Katalogu Allegro"]
    assert window.ustawienia == before
