import pytest
from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QFileDialog, QWidget

from vexlab.adaptery.katalog_sqlite import KatalogSQLite
from vexlab.adaptery.logo_producenta import LokalneLogoProducenta
from vexlab.gui.producenci import StronaProducentow
from vexlab.przypadki_uzycia.bledy import BladScenariuszaKatalogu
from vexlab.przypadki_uzycia.producenci import (
    DaneProducenta,
    RejestrProducentow,
    WczytajLogoProducenta,
)
from vexlab.rdzen.kontrakty import BladTechniczny


@pytest.fixture
def panel(qtbot, tmp_path):
    root = QWidget()
    qtbot.addWidget(root)
    service = RejestrProducentow(KatalogSQLite(tmp_path / "k.sqlite3"))
    jobs = []
    w = StronaProducentow(
        service,
        lambda *a: jobs.append(a),
        root,
        wczytaj_logo=WczytajLogoProducenta(LokalneLogoProducenta()),
    )
    w._test_parent = root
    w.resize(1100, 700)
    root.resize(1100, 700)
    root.show()
    w.show()
    return w, service, jobs


def wykonaj(jobs):
    praca, gotowe, blad = jobs[-1]
    try:
        result = praca()
    except (BladScenariuszaKatalogu, BladTechniczny) as exc:
        blad(getattr(exc, "kod", "TECHNICZNY"), str(exc))
    else:
        gotowe(result)


def logo_file(tmp_path):
    p = tmp_path / "logo.png"
    image = QImage(800, 400, QImage.Format.Format_ARGB32)
    image.fill(QColor("#3B82F6"))
    assert image.save(str(p))
    return p


def test_formularz_zapisuje_profil_i_prawdziwe_logo_dopiero_po_zapisie(
    panel, tmp_path, monkeypatch
):
    w, service, jobs = panel
    p = logo_file(tmp_path)
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a: (str(p), ""))
    w.otworz_formularz(None)
    d = w.formularz
    d.nazwa.setText("Test profilu")
    d.kraj.setCurrentIndex(d.kraj.findData("PL"))
    d.email.setText("kontakt@example.test")
    d.telefon.setText("+48 123 456 789")
    d.wczytaj_logo.click()
    assert not d.zapisz.isEnabled() and service.lista() == []
    wykonaj(jobs)
    assert d.zapisz.isEnabled() and d.logo_dane
    assert service.lista() == []
    d.zapisz.click()
    wykonaj(jobs)
    wykonaj(jobs)  # odczyt po udanym zapisie
    (a,) = service.lista()
    assert a.kraj == "PL" and a.email == "kontakt@example.test" and a.logo
    assert a.telefon == "+48 123 456 789" and a.aktualizacja_utc
    assert not w.inspector.logo.pixmap().isNull()
    assert w.inspector.pola["Kraj"].text() == "Polska"
    assert w.inspector.pola["E-mail"].text() == a.email
    assert w.inspector.pola["Telefon"].text() == a.telefon
    w.szukaj.setText(a.email)
    assert w.filtr.rowCount() == 1
    w.otworz_formularz(a)
    assert w.formularz.kraj.currentData() == "PL" and w.formularz.logo_dane == a.logo
    w.formularz.usun_logo.click()
    w.formularz.reject()
    assert service.lista() == [a]


def test_bledny_email_nie_kasuje_formularza_lub_logo(panel, tmp_path):
    w, service, jobs = panel
    logo = LokalneLogoProducenta().przygotuj(logo_file(tmp_path))
    w.otworz_formularz(None)
    d = w.formularz
    d.nazwa.setText("Test błędu")
    d.email.setText("błędny adres")
    d.logo_dane = logo
    d.zapisz.click()
    wykonaj(jobs)
    assert "e-mail" in d.blad.text() and d.isVisible()
    assert d.email.text() == "błędny adres" and d.logo_dane == logo
    assert d.zapisz.isEnabled() and service.lista() == []


def test_nieprawidlowy_plik_nie_nadpisuje_poprzedniego_logo(panel, tmp_path, monkeypatch):
    w, service, jobs = panel
    logo = LokalneLogoProducenta().przygotuj(logo_file(tmp_path))
    a = service.dodaj(DaneProducenta("Test", logo=logo))
    bad = tmp_path / "bad.png"
    bad.write_bytes(b"not-image")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a: (str(bad), ""))
    w.otworz_formularz(a)
    d = w.formularz
    d.wczytaj_logo.click()
    wykonaj(jobs)
    assert d.logo_dane == logo and d.blad.text() and d.zapisz.isEnabled()
    assert service.lista() == [a]


def test_konflikt_wersji_zachowuje_calosc_profilu(panel):
    w, service, jobs = panel
    a = service.dodaj(DaneProducenta("Test", kraj="PL"))
    w.otworz_formularz(a)
    d = w.formularz
    d.kraj.setCurrentIndex(d.kraj.findData("FR"))
    d.email.setText("moj@example.test")
    service.edytuj(a.id, a.wersja, DaneProducenta("Test 2", kraj="GB"))
    d.zapisz.click()
    wykonaj(jobs)
    assert d.kraj.currentData() == "FR" and d.email.text() == "moj@example.test"
    assert "innym formularzu" in d.blad.text() and d.isVisible()
    assert service.lista()[0].kraj == "GB"
