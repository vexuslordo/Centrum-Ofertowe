import pytest
from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QLineEdit,
    QVBoxLayout,
)

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.design_system import zastosuj_motyw
from vexlab.gui.parametry_szkicu_premium import WidokParametrowSzkicu
from vexlab.przypadki_uzycia.powloka import Motyw


def formularz(qtbot, count):
    d = QDialog()
    qtbot.addWidget(d)
    root = QVBoxLayout(d)
    w = WidokParametrowSzkicu(d, "Produkt testowy " * 6, "123456", 195)
    root.addWidget(w)
    for i in range(count):
        name = (
            "Numer katalogowy producenta",
            "Waga z opakowaniem",
            "Kod taryfy celnej",
            "Stan opakowania",
            "Inny parametr",
        )[i % 5] + f" {i}"
        pole = QComboBox() if i % 2 else QLineEdit()
        if isinstance(pole, QComboBox):
            pole.addItem("Wybierz wartość", "")
            pole.addItem("Wartość testowa", "test")
        check = QCheckBox(name)
        w.dodaj_parametr(name, i % 3 == 0, pole, check)
    buttons = QDialogButtonBox(
        QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
    )
    buttons.button(QDialogButtonBox.StandardButton.Save).setText("Zastosuj do 195 ofert")
    w.przyciski(buttons)
    d.show()
    return d, w


@pytest.mark.parametrize("count", [1, 10, 50, 100])
def test_dynamiczny_formularz_zachowuje_pola_i_dostepna_stopke(qtbot, qapp, count):
    for theme in (Motyw.CIEMNY, Motyw.JASNY):
        zastosuj_motyw(qapp, theme)
        d, w = formularz(qtbot, count)
        assert len(w.karty) == count
        assert sum(w.liczniki) == count
        for width, height in ((1536, 1024), (1366, 768), (760, 640)):
            d.resize(width, height)
            for _ in range(5):
                qapp.processEvents()
            for i in range(2):
                w.tabs.setCurrentIndex(i)
                scroll = w.tabs.widget(i)
                qtbot.waitUntil(lambda scroll=scroll: scroll.horizontalScrollBar().maximum() == 0)
                scroll.verticalScrollBar().setValue(scroll.verticalScrollBar().maximum())
                qapp.processEvents()
                button = d.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save)
                assert button.isVisible()
                assert d.rect().contains(QRect(button.mapTo(d, QPoint()), button.size()))
                assert w.tabs.geometry().bottom() < button.mapTo(w, QPoint()).y()
        d.reject()
    zastosuj_motyw(qapp, Motyw.CIEMNY)


def test_zwijanie_grup_i_zrodla_nie_gubia_wartosci(qtbot):
    d, w = formularz(qtbot, 10)
    w.tabs.setCurrentIndex(1)
    card = next(k for k in w.karty if isinstance(k.pole, QLineEdit) and not k.wymagany)
    card.pole.setText("Własna wartość")
    source = QComboBox()
    source.addItem("Wpisana wartość", "")
    source.addItem("SKU z paczki", "sku")
    card.form.addRow("Źródło wartości", source)
    w.zrodlo(card.pole, source)
    source.setCurrentIndex(1)
    assert "każdej pozycji" in card.stan.text()
    for group in w.grupy.values():
        group.przycisk.click()
        assert group.host.isHidden()
        group.przycisk.click()
        assert not group.host.isHidden()
    assert card.pole.text() == "Własna wartość" and source.currentData() == "sku"
    source.setCurrentIndex(0)
    assert card.stan.text() == "Wartość w formularzu"
    d.reject()


def test_nowy_widok_anulowania_zachowuje_wybor_i_ustawienia(
    qtbot, nowe_produkty_fixture, monkeypatch
):
    w, jobs = panel(qtbot, nowe_produkty_fixture)
    w.przygotuj()
    wykonaj(jobs)
    w.zaznacz_widoczne()
    original, selection = dict(w.ustawienia), w.wybrane()

    def anuluj(d):
        view = d.findChild(WidokParametrowSzkicu)
        assert d.isMaximized()
        assert view is not None and sum(view.liczniki) > 0
        card = next(k for k in view.karty if isinstance(k.pole, QComboBox))
        qtbot.mouseClick(card.nazwa, Qt.MouseButton.LeftButton)
        assert card.nazwa.check.isChecked()
        assert "Pola: 1" in view.podsumowanie.text()
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(QDialog, "exec", anuluj)
    w.uzupelnij(True)
    assert w.ustawienia == original and w.wybrane() == selection
    assert "POST" not in nowe_produkty_fixture[1].calls


def test_wymagane_parametry_rozkladaja_sie_w_kolumny_bez_utraty_wartosci(qtbot, qapp):
    d, w = formularz(qtbot, 18)
    fields = [card.pole for card in w.wymagane_karty if isinstance(card.pole, QLineEdit)]
    for i, field in enumerate(fields):
        field.setText(f"Wartość {i}")
    for width, height, cols in ((1366, 740, 2), (1920, 1000, 3), (760, 640, 1), (1536, 820, 2)):
        d.resize(width, height)
        qtbot.waitUntil(lambda cols=cols: w._uklad_wymaganych[0] == cols)
        qapp.processEvents()
        assert [field.text() for field in fields] == [f"Wartość {i}" for i in range(len(fields))]
        if width >= 1366:
            qtbot.waitUntil(lambda: w.tabs.widget(0).verticalScrollBar().maximum() == 0)
        assert w.tabs.widget(0).horizontalScrollBar().maximum() == 0
    d.reject()
