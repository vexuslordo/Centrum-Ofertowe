"""Podgląd, zakres i potwierdzenie aktualizacji danymi paczki."""

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox, QWidget

from tests.gui.test_osadzone_przygotowanie import osadzone as osadzone
from tests.integration.test_aktualizacja_paczki_allegro import aktualizacja as aktualizacja
from vexlab.gui.aktualizacja_paczki_allegro import AktualizacjaPaczkiAllegro


@pytest.fixture
def dialog(qtbot, aktualizacja):
    service, api, _, session, offer, _ = aktualizacja
    parent = QWidget()
    qtbot.addWidget(parent)
    jobs = []
    w = AktualizacjaPaczkiAllegro(
        parent,
        service,
        session,
        ((offer, "PLN", 7),),
        lambda *args: jobs.append(args),
        lambda: True,
    )
    w.show()
    yield w, jobs, api
    w.reject()


def wykonaj(jobs):
    task, done, failed = jobs.pop(0)
    done(task())


def preview(w, jobs):
    w.pola["name"].setChecked(True)
    w.dopasowanie()
    wykonaj(jobs)
    assert w.ident(0) == "123"
    w.przygotuj()
    wykonaj(jobs)


def test_podglad_bez_zapisu_i_domyslne_anulowanie(dialog, monkeypatch):
    w, jobs, api = dialog
    assert not jobs and api.patches == 0
    preview(w, jobs)
    w.tabela.selectRow(0)
    assert "Stary tytul motocykla" in w.szczegoly.toPlainText()
    assert w.zapisz_przycisk.isEnabled() and api.patches == api.uploads == 0
    seen = []
    monkeypatch.setattr(
        "vexlab.gui.aktualizacja_paczki_allegro.potwierdz_aktualizacje",
        lambda *a: seen.append(a) or QMessageBox.StandardButton.No,
    )
    w.zapisz()
    assert seen[-1][-1] == QMessageBox.StandardButton.No
    assert not jobs and api.patches == 0


def test_zatwierdzony_zapis_zaznaczonej_pozycji(dialog, monkeypatch):
    w, jobs, api = dialog
    preview(w, jobs)
    monkeypatch.setattr(
        "vexlab.gui.aktualizacja_paczki_allegro.potwierdz_aktualizacje",
        lambda *a: QMessageBox.StandardButton.Yes,
    )
    w.zapisz()
    assert w.trwa
    w.reject()
    assert w.isVisible()
    wykonaj(jobs)
    assert api.patches == 0  # Escape zatrzymał przed pierwszym żądaniem.
    assert not w.trwa


def test_sukces_nie_zostawia_aktywnego_przycisku_ponowienia(dialog, monkeypatch):
    w, jobs, api = dialog
    preview(w, jobs)
    monkeypatch.setattr(
        "vexlab.gui.aktualizacja_paczki_allegro.potwierdz_aktualizacje",
        lambda *a: QMessageBox.StandardButton.Yes,
    )
    w.zapisz()
    wykonaj(jobs)
    assert api.patches == 1
    assert w.tabela.item(0, 3).text() == "Zaktualizowano"
    assert not w.zapisz_przycisk.isEnabled()
    w.zapisz()
    assert not jobs


def test_zmiana_pol_lub_celu_uniewaznia_podglad(dialog):
    w, jobs, api = dialog
    preview(w, jobs)
    w.cele[0].setEditText("456")
    assert not w.plany and not w.zapisz_przycisk.isEnabled()
    w.zapisz()
    assert not jobs and api.patches == 0


def test_odznaczona_pozycja_nie_trafia_do_zapisu(dialog):
    w, jobs, api = dialog
    preview(w, jobs)
    w.wybor[0].setChecked(False)
    w.zapisz()
    assert not jobs and api.patches == 0


def test_niejednoznaczne_dopasowanie_wymaga_wyboru(dialog):
    from dataclasses import replace

    w, jobs, api = dialog
    api.matches = (*api.matches, replace(api.matches[0], ident="456"))
    w.dopasowanie()
    wykonaj(jobs)
    assert not w.ident(0)
    w.przygotuj()
    assert not jobs and not w.plany and api.patches == 0


@pytest.mark.parametrize("dark", [True, False])
def test_okno_miesci_akcje_w_obu_motywach(dialog, qtbot, qapp, dark):
    from PySide6.QtCore import QPoint, QRect

    from vexlab.gui.design_system import zastosuj_motyw
    from vexlab.przypadki_uzycia.powloka import Motyw

    w, jobs, api = dialog
    zastosuj_motyw(qapp, Motyw.CIEMNY if dark else Motyw.JASNY)
    w.showNormal()
    for width, height in ((1366, 768), (900, 720), (1920, 1080)):
        w.resize(width, height)
        qapp.processEvents()
        assert w.width() <= width and w.height() <= height
        for button in (w.podglad, w.zapisz_przycisk, w.sprawdz_przycisk):
            qtbot.waitUntil(
                lambda b=button: w.rect().contains(QRect(b.mapTo(w, QPoint()), b.size()))
            )
    assert not jobs and api.patches == 0
    zastosuj_motyw(qapp, Motyw.CIEMNY)


def test_akcja_w_przygotowaniu_przekazuje_zaznaczony_zakres(osadzone, aktualizacja, monkeypatch):
    from PySide6.QtCore import Signal
    from PySide6.QtWidgets import QDialog

    _, d, _, jobs, offers = osadzone
    d.aktualizacja_paczki = aktualizacja[0]
    d.tabela.selectRow(1)
    received = []

    class Preview(QDialog):
        praca_zmieniona = Signal(bool)

        def __init__(self, parent, service, session, data, run, current, **kwargs):
            super().__init__(parent)
            received.extend(data)

        def exec(self):
            self.praca_zmieniona.emit(True)
            assert d.trwa
            self.praca_zmieniona.emit(False)
            return 0

    monkeypatch.setattr("vexlab.gui.nowe_szkice_allegro.AktualizacjaPaczkiAllegro", Preview)
    d.aktualizuj_z_paczki()
    assert len(received) == 1 and received[0][0].sku == offers[1].sku
    assert not jobs and not d.trwa


def test_jeden_cel_dla_dwoch_pozycji_blokuje_podglad(dialog, qtbot, aktualizacja):
    w, jobs, api = dialog
    service, _, _, session, offer, _ = aktualizacja
    second = AktualizacjaPaczkiAllegro(
        w,
        service,
        session,
        ((offer, "PLN", 1), (offer, "PLN", 2)),
        lambda *args: jobs.append(args),
        lambda: True,
    )
    second.pola["name"].setChecked(True)
    second.cele[0].setEditText("123")
    second.cele[1].setEditText("123")
    second.przygotuj()
    assert not jobs and not second.plany and api.patches == 0
    second.reject()


def test_klikniecie_nazwy_sku_zmienia_zaznaczenie(dialog, qtbot):
    from PySide6.QtCore import QPoint

    w, jobs, api = dialog
    check = w.wybor[0]
    qtbot.mouseClick(check, Qt.MouseButton.LeftButton, pos=QPoint(35, check.height() // 2))
    assert w.wybrane() == ()
    qtbot.mouseClick(check, Qt.MouseButton.LeftButton, pos=QPoint(35, check.height() // 2))
    assert w.wybrane() == (0,)
    assert not jobs and api.patches == 0


def test_brak_dopasowania_nie_blokuje_pozostalych_ofert(dialog, aktualizacja, monkeypatch):
    w, jobs, api = dialog
    service, _, _, session, offer, _ = aktualizacja
    second = AktualizacjaPaczkiAllegro(
        w,
        service,
        session,
        ((offer, "PLN", 1), (offer, "PLN", 2)),
        lambda *args: jobs.append(args),
        lambda: True,
    )
    second.pola["name"].setChecked(True)
    second.cele[0].setEditText("123")
    second.przygotuj()
    wykonaj(jobs)
    assert set(second.plany) == {0}
    assert second.zapisz_przycisk.isEnabled()
    assert "Gotowe do aktualizacji: 1" in second.podsumowanie.text()
    seen = []
    monkeypatch.setattr(
        "vexlab.gui.aktualizacja_paczki_allegro.potwierdz_aktualizacje",
        lambda *args: seen.append(args) or QMessageBox.StandardButton.Yes,
    )
    second.zapisz()
    assert "Pominięte z zaznaczenia: 1" in seen[0][2]
    wykonaj(jobs)
    assert api.patches == 1
    assert second.tabela.item(1, 3).text() == "Brak dopasowania"
    second.reject()


def test_tylko_dopasowane_oraz_odznaczanie_dzialaja(dialog):
    w, jobs, api = dialog
    w.zaznacz("dopasowane")
    assert not w.wybrane()
    w.cele[0].setEditText("123")
    w.zaznacz("dopasowane")
    assert w.wybrane() == (0,)
    w.zaznacz("brak")
    assert not w.wybrane()
    assert not jobs and api.patches == 0


def test_wizualny_podglad_ma_zdjecie_i_formatowany_opis(dialog):
    import json

    from PySide6.QtCore import QBuffer, QIODevice
    from PySide6.QtGui import QColor, QImage

    from vexlab.gui.podglad_oferty import ObrazPodgladu, TekstSekcji

    w, jobs, api = dialog
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    picture = QImage(10, 10, QImage.Format.Format_ARGB32)
    picture.fill(QColor("#3B82F6"))
    picture.save(buffer, "PNG")
    url = json.loads(api.current.dane)["images"][0]
    w.obrazy.cache[url] = bytes(buffer.data())
    preview(w, jobs)
    assert w.widoki.currentIndex() == 1
    assert any(not item.obraz.isNull() for item in w.podglad_po.findChildren(ObrazPodgladu))
    assert any(item.toPlainText() == "Stary" for item in w.podglad_po.findChildren(TekstSekcji))
    w.widoki.setCurrentIndex(0)
    assert any(not item.obraz.isNull() for item in w.podglad_przed.findChildren(ObrazPodgladu))
    assert not jobs and api.patches == 0


def test_edytor_kodow_dostaje_sku_ean_i_dopasowane_id(dialog, monkeypatch):
    from PySide6.QtWidgets import QDialog, QLabel

    w, jobs, api = dialog
    w.edycja = object()
    w.cele[0].setEditText("123")
    captured = []

    class Codes(QDialog):
        def __init__(self, parent, service, session, ids, run, current, dane_paczki):
            super().__init__(parent)
            self.info = QLabel(self)
            captured.append((ids, dane_paczki))

        def exec(self):
            assert w.trwa
            return 0

    monkeypatch.setattr("vexlab.gui.aktualizacja_paczki_allegro.EdycjaOfertAllegro", Codes)
    w.edytuj_kody()
    offer = w.dane[0][0]
    assert captured == [(("123",), {"123": (offer.sku, offer.ean)})]
    assert not w.trwa and not jobs and api.patches == 0


def test_kandydaci_z_duplikatow_nie_wybieraja_wieloznacznego_celu(dialog):
    from vexlab.przypadki_uzycia.duplikaty_allegro import IstniejacaOferta

    w, jobs, api = dialog
    offer = w.dane[0][0]
    w.ustaw_kandydatow(
        0,
        (
            IstniejacaOferta("123", offer.tytul, offer.sku, "ACTIVE"),
            IstniejacaOferta("456", offer.tytul, offer.sku, "ACTIVE"),
        ),
    )
    assert w.cele[0].count() == 2 and not w.ident(0)
    assert not jobs and api.patches == 0


def test_automatyczny_podglad_nie_zapisuje_i_wymaga_zgody(dialog, qtbot, monkeypatch):
    w, jobs, api = dialog
    w.przygotuj_automatycznie()
    assert w.tryb_prosty and len(jobs) == 1
    wykonaj(jobs)  # odczyt dopasowania
    qtbot.waitUntil(lambda: len(jobs) == 1)
    wykonaj(jobs)  # odczyt i plan
    assert w.plany and api.patches == api.uploads == 0
    assert {k for k, v in w.pola.items() if v.isChecked()} == {"name", "description", "images"}
    monkeypatch.setattr(
        "vexlab.gui.aktualizacja_paczki_allegro.potwierdz_aktualizacje",
        lambda *args: QMessageBox.StandardButton.No,
    )
    w.zapisz()
    assert not jobs and api.patches == 0


def test_automatyczna_aktualizacja_bez_opisu_i_zdjec_zachowuje_ich_dane(dialog):
    from dataclasses import replace

    w, _, _ = dialog
    offer, currency, quantity = w.dane[0]
    w.dane = ((replace(offer, zdjecia=(), opis="", sekcje=()), currency, quantity),)
    w.tryb_prosty = True
    assert w._pola_pozycji(0, frozenset({"name", "images", "description"})) == {"name"}


def test_aktualizacja_opublikowanych_automatycznie_przygotowuje_wszystkie_pola(dialog, qtbot):
    from vexlab.przypadki_uzycia.duplikaty_allegro import IstniejacaOferta

    w, jobs, api = dialog
    w.tylko_opublikowane = True
    offer = w.dane[0][0]
    api.matches = (
        IstniejacaOferta("999", offer.tytul, offer.sku, "INACTIVE"),
        IstniejacaOferta("123", offer.tytul, offer.sku, "ACTIVE"),
    )
    w.przygotuj_automatycznie()
    wykonaj(jobs)
    qtbot.waitUntil(lambda: len(jobs) == 1)
    wykonaj(jobs)
    assert w.ident(0) == "123"
    assert w.cele[0].count() == 1
    assert set(w.plany[0].wybrane) == {"name", "description", "images", "sellingMode", "stock"}
    assert w.zapisz_przycisk.isEnabled()
    assert api.patches == api.uploads == 0


def test_aktualizacja_opublikowanych_nie_wybiera_pierwszego_z_dwoch_celow(dialog):
    from vexlab.przypadki_uzycia.duplikaty_allegro import IstniejacaOferta

    w, jobs, api = dialog
    w.tylko_opublikowane = True
    offer = w.dane[0][0]
    w.ustaw_kandydatow(
        0,
        (
            IstniejacaOferta("123", offer.tytul, offer.sku, "ACTIVE"),
            IstniejacaOferta("456", offer.tytul, offer.sku, "ACTIVE"),
        ),
    )
    assert not w.ident(0)
    w.przygotuj()
    assert not jobs and not w.plany and api.patches == 0


def test_async_sam_sprawdza_wynik_bez_powtornego_patch_i_zachowuje_podglad(dialog, monkeypatch):
    w, jobs, api = dialog
    preview(w, jobs)
    api.pending = True
    monkeypatch.setattr(
        "vexlab.gui.aktualizacja_paczki_allegro.potwierdz_aktualizacje",
        lambda *args: QMessageBox.StandardButton.Yes,
    )
    w.zapisz()
    wykonaj(jobs)
    assert api.patches == 1 and w.oczekujace == {0: "123"}
    assert 0 in w.podglady_zapisow and not w._gotowe()
    assert w.timer_wyniku.isActive()
    w.pokaz_roznice()
    assert w.podglad_po.widget() is not None
    api.pending = False
    w.timer_wyniku.stop()
    w._sprawdz_oczekujace()
    wykonaj(jobs)
    assert w.tabela.item(0, 3).text() == "Zaktualizowano"
    assert not w.oczekujace and api.patches == 1
    assert not w.zapisz_przycisk.isEnabled()


def test_oczekiwanie_ma_limit_trzech_odczytow_i_zamkniecie_je_zatrzymuje(dialog):
    w, jobs, _ = dialog
    w.oczekujace = {0: "123"}
    for _ in range(3):
        w._sprawdz_oczekujace()
        wykonaj(jobs)
        w.timer_wyniku.stop()
    assert w._odczyty == 3
    w._sprawdz_oczekujace()
    assert not jobs
    w._odczyty = 0
    w.reject()
    w._sprawdz_oczekujace()
    assert not jobs and not w.timer_wyniku.isActive()


def test_wynik_jest_jednoznaczny_i_widoczny_bez_przelaczania_zakladek(dialog):
    w, _, _ = dialog
    w.tabela.selectRow(0)
    w.wynik(0, "Zaktualizowano")
    w.pokaz_roznice()
    assert "Potwierdzono odczytem" in w.komunikat_wyniku.text()
    assert "Zaktualizowano: 1" in w.podsumowanie.text()
    w.wynik(0, "Sprawdź wynik\nNie potwierdzono zgodności danych.")
    w.pokaz_roznice()
    assert w.tabela.item(0, 3).text() == "Nie potwierdzono zmian"
    assert "Zaktualizowano: 0" in w.podsumowanie.text()
    assert "Nie potwierdzono zmian: 1" in w.podsumowanie.text()


def test_rozwiazanie_blokady_pyta_a_zgoda_przygotowuje_bez_patch(dialog, qtbot, monkeypatch):
    from vexlab.przypadki_uzycia.edycja_ofert_allegro import EdytujOfertyAllegro
    from vexlab.przypadki_uzycia.zapis_szkicu_allegro import ProbaZapisu

    w, jobs, api = dialog
    preview(w, jobs)
    key = EdytujOfertyAllegro.klucz(w.sesja, "123")
    w.serwis.rejestr.rozpocznij(key, ProbaZapisu("f" * 64, "old-op"))
    answers = []
    monkeypatch.setattr(
        QMessageBox, "question", lambda *a: answers.append(a) or QMessageBox.StandardButton.Yes
    )
    w.rozwiaz_blokade()
    wykonaj(jobs)
    qtbot.waitUntil(lambda: len(jobs) == 1)
    assert answers[0][-1] == QMessageBox.StandardButton.No
    wykonaj(jobs)
    assert 0 in w.plany and w.zapisz_przycisk.isEnabled()
    assert w.serwis.rejestr.odczytaj(key) is None
    assert api.patches == api.uploads == 0
