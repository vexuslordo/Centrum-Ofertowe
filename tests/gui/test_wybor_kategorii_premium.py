from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import QScreen
from PySide6.QtWidgets import QDialog, QLabel, QScrollArea, QWidget

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.design_system import zastosuj_motyw
from vexlab.gui.wybor_kategorii_allegro import WyborKategoriiAllegro
from vexlab.przypadki_uzycia.powloka import Motyw


def okno(qtbot):
    root = QWidget()
    qtbot.addWidget(root)
    d = WyborKategoriiAllegro(root, "Produkt testowy " * 20, 17)
    d._root_test = root
    d.show()
    return d


def test_caly_formularz_miesci_sie_bez_przewijania(qtbot, qapp, monkeypatch):
    for theme in (Motyw.CIEMNY, Motyw.JASNY):
        zastosuj_motyw(qapp, theme)
        for width, height in ((1920, 1040), (1366, 728), (1024, 728), (800, 720), (800, 600)):
            monkeypatch.setattr(
                QScreen, "availableGeometry", lambda _, w=width, h=height: QRect(0, 0, w, h)
            )
            d = okno(qtbot)
            for _ in range(5):
                qapp.processEvents()
            assert not d.findChildren(QScrollArea)
            assert d.width() <= width - 48 and d.height() <= height - 80
            for widget in (d.fraza, d.szukaj, d.wybor, d.razem, d.info, d.anuluj, d.ok):
                assert widget.isVisible()
                rect = QRect(widget.mapTo(d, QPoint()), widget.size())
                assert d.rect().contains(rect), (theme, width, height, widget.objectName(), rect)
            assert d.obszar.geometry().bottom() < d.anuluj.geometry().top()
            d.reject()
    zastosuj_motyw(qapp, Motyw.CIEMNY)


def test_staly_rozmiar_zachowuje_wpisane_dane(qtbot):
    d = okno(qtbot)
    d.wybor.addItem("Kategoria testowa", "123")
    d.wybor.setCurrentIndex(1)
    d.razem.setChecked(True)
    d.fraza.setText("Własna fraza")
    assert not d.windowFlags() & Qt.WindowType.WindowMaximizeButtonHint
    assert not d.isSizeGripEnabled()
    size = d.size()
    d.resize(2000, 2000)
    assert d.size() == size and d.minimumSize() == d.maximumSize()
    assert d.fraza.text() == "Własna fraza"
    assert d.wybor.currentData() == "123" and d.razem.isChecked()
    d.reject()


def test_enter_wyszukuje_a_anulowanie_nie_zmienia_paczki(qtbot, nowe_produkty_fixture, monkeypatch):
    w, jobs = panel(qtbot, nowe_produkty_fixture)
    w.tabela.selectRow(0)
    original = dict(w.ustawienia)

    def anuluj(d):
        d.show()
        assert not d.ok.isEnabled()
        d.fraza.setText("Wyszukaj test")
        qtbot.keyClick(d.fraza, Qt.Key.Key_Return)
        assert len(jobs) == 1 and w.trwa
        wykonaj(jobs)
        assert not d.ok.isEnabled()
        d.wybor.setCurrentIndex(1)
        assert d.ok.isEnabled()
        d.anuluj.click()
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(QDialog, "exec", anuluj)
    w.nowy_produkt()
    assert dict(w.ustawienia) == original
    assert "POST" not in nowe_produkty_fixture[1].calls


def test_blad_i_brak_wynikow_nie_pozwalaja_zatwierdzic(qtbot, nowe_produkty_fixture, monkeypatch):
    w, jobs = panel(qtbot, nowe_produkty_fixture)
    w.tabela.selectRow(0)

    def sprawdz(d):
        d.szukaj.click()
        fn, success, failure = jobs.pop(0)
        success(())
        assert "Brak kategorii" in d.info.text() and not d.ok.isEnabled()
        d.szukaj.click()
        fn, success, failure = jobs.pop(0)
        failure("SIEC", "Nie można pobrać kategorii")
        assert "Nie można pobrać kategorii" in d.info.text()
        assert not d.ok.isEnabled() and not w.trwa and d.isEnabled()
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(QDialog, "exec", sprawdz)
    w.nowy_produkt()
    assert "POST" not in nowe_produkty_fixture[1].calls


def test_opcje_masowa_mozna_przelaczyc_opisem_i_klawiatura(qtbot):
    d = okno(qtbot)
    assert not d.razem.isChecked()
    title = d.findChild(QLabel, "naglowekOpcjiKategorii")
    qtbot.mouseClick(title, Qt.MouseButton.LeftButton)
    assert d.razem.isChecked()
    qtbot.keyClick(d.razem, Qt.Key.Key_Space)
    assert not d.razem.isChecked()
    d.reject()
