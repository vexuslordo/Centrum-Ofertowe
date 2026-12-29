"""Izolowane scenariusze dwóch kanałów, bez żądań do sklepów."""

from dataclasses import replace

import pytest
from PySide6.QtWidgets import QMessageBox, QProgressBar, QTabWidget, QVBoxLayout, QWidget

from vexlab.gui.nowe_szkice_allegro import DialogNowychSzkicow
from vexlab.gui.paczki_ofert import StronaPaczek
from vexlab.gui.ustawienia_presta_ofert import EdycjaOfertyPresta, UstawieniaPaczekPresta
from vexlab.przypadki_uzycia.paczki_ofert import ElementPodgladu
from vexlab.przypadki_uzycia.prestashop import BladPresta, KategoriaPresta, KonfiguracjaPresta
from vexlab.przypadki_uzycia.szkice_presta import OfertaPresta, SlownikiOfertPresta, WynikPresta


class Presta:
    def __init__(self):
        self.calls = []
        self.awaria = False
        self.api = self

    def sprawdz_sklep(self, k):
        return "PLN"

    def slowniki(self, k):
        return SlownikiOfertPresta((), (), "PLN", "1")

    def kategorie(self, k):
        return (KategoriaPresta("2", "1", "Kategoria", True),)

    def wykonaj(self, k, o, stop, **kwargs):
        self.calls.append((o, kwargs))
        if self.awaria:
            raise BladPresta("SIEC", "Brak potwierdzenia")
        return WynikPresta(o.sku, "Nieaktywne", "Potwierdzono active=0", "100")

    def wynik_bledu(self, k, o, powod):
        return WynikPresta(o.sku, "Sprawdź wynik", powod)


def wykonaj(jobs):
    praca, sukces, blad = jobs[-1]
    sukces(praca())


def panel(qtbot, fixture):
    a, _, _, sesja, oferta, ustawienia = fixture
    jobs = []
    p = Presta()
    k = KonfiguracjaPresta("https://sklep.example/", "a" * 32, "1", "1", "2")
    parent = QWidget()
    qtbot.addWidget(parent)
    w = DialogNowychSzkicow(
        parent,
        a,
        sesja,
        (oferta,),
        lambda *args: jobs.append(args),
        wysylka_presta=p,
        konfiguracja_presta=lambda: k,
        polacz_presta=p,
    )
    w._parent_test = parent
    w.automatyczny_dobor.setChecked(False)
    w.kompletny.setChecked(False)
    w.waluta.setCurrentIndex(w.waluta.findData("PLN"))
    w.ustawienia[0] = ustawienia
    w.przygotuj()
    wykonaj(jobs)
    c = w.kanaly
    c.konfiguracja = k
    c.plany = {
        0: OfertaPresta(
            "SKLEP-1",
            "Tytuł sklepu",
            "<p>Opis sklepu</p>",
            netto="15.50",
            waluta="PLN",
            ilosc=7,
            kategoria="2",
        )
    }
    c.presta.setChecked(True)
    return w, c, p, k, jobs


@pytest.mark.parametrize("awaria", [False, True])
def test_wspolna_wysylka_nie_powtarza_allegro_po_wyniku_presta(
    qtbot, nowe_szkice_fixture, monkeypatch, awaria
):
    w, c, p, _, jobs = panel(qtbot, nowe_szkice_fixture)
    api_a = nowe_szkice_fixture[1]
    p.awaria = awaria
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.Yes)
    c.tworz()
    wykonaj(jobs)
    assert w.wyniki[0].stan == "Utworzono szkic"
    assert p.calls[0][0].sku == "SKLEP-1" and p.calls[0][0].ilosc == 7
    assert w.oferty[0].sku != "SKLEP-1"
    c.wyslij(False)
    wykonaj(jobs)
    assert api_a.calls.count("POST") == 1
    assert len(p.calls) == (2 if awaria else 1)
    assert c.raport.isEnabled()
    assert w.tabela.columnWidth(1) >= 320
    assert "PrestaShop" in w.podsumowanie.text()


def test_tylko_presta_i_sprawdzanie_bez_allegro(qtbot, nowe_szkice_fixture):
    w, c, p, _, jobs = panel(qtbot, nowe_szkice_fixture)
    c.allegro.setChecked(False)
    c.wyslij(False)
    wykonaj(jobs)
    c.wyslij(True)
    wykonaj(jobs)
    assert "POST" not in nowe_szkice_fixture[1].calls
    assert p.calls[-1][1]["sprawdzenie"]
    assert w.wyniki[0].stan != "Utworzono szkic"


def test_anulowanie_nie_wykonuje_zapisow(qtbot, nowe_szkice_fixture):
    w, c, p, _, jobs = panel(qtbot, nowe_szkice_fixture)
    c.wyslij(False)
    w.stop.set()
    wykonaj(jobs)
    assert not p.calls and "POST" not in nowe_szkice_fixture[1].calls
    assert c.wyniki[0].stan == "Wstrzymano"


def test_brak_kanalow_i_zmiana_konfiguracji_blokuja_zapis(qtbot, nowe_szkice_fixture, monkeypatch):
    w, c, p, k, jobs = panel(qtbot, nowe_szkice_fixture)
    c.allegro.setChecked(False)
    c.presta.setChecked(False)
    assert not w.utworz_przycisk.isEnabled()
    w.wyslij(False)
    assert len(jobs) == 1
    c.presta.setChecked(True)
    c.czytaj = lambda: replace(k, sklep="2")
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: None)
    c.wyslij(False)
    assert len(jobs) == 1 and not p.calls


def test_edycja_wszystkich_pol_nie_zmienia_zrodla(qtbot, nowe_szkice_fixture):
    w, c, p, k, jobs = panel(qtbot, nowe_szkice_fixture)
    source = w.oferty
    d = UstawieniaPaczekPresta(w, source, c.plany, k, p, p, lambda *a: jobs.append(a))
    qtbot.addWidget(d)
    wykonaj(jobs)
    o = d.oferty[0]
    editor = EdycjaOfertyPresta(d, o, d.kategorie, d.slowniki)
    qtbot.addWidget(editor)
    editor.sku.setText("ODDZIELNY")
    editor.tytul.setText("Inny tytuł")
    editor.opis.setPlainText("Inny opis")
    editor.skrot.setPlainText("Skrót")
    editor.netto.setText("200")
    editor.ilosc.setValue(12)
    editor.zdjecia.setPlainText("https://images.example/presta.jpg")
    editor.accept()
    assert editor.wynik.sku == "ODDZIELNY"
    assert editor.wynik.zdjecia == ("https://images.example/presta.jpg",)
    assert editor.wynik.skrot == "Skrót" and editor.wynik.netto == "200"
    assert source == w.oferty and c.plany[0] == o


def test_zamkniety_edytor_ignoruje_spozniony_odczyt(qtbot, nowe_szkice_fixture):
    w, c, p, k, jobs = panel(qtbot, nowe_szkice_fixture)
    d = UstawieniaPaczekPresta(w, w.oferty, {}, k, p, p, lambda *a: jobs.append(a))
    qtbot.addWidget(d)
    d.reject()
    wykonaj(jobs)
    assert not d.wynik and not d.slowniki.waluta


def test_kopia_zawiera_opis_i_zdjecia_z_sekcji_paczki(qtbot, nowe_szkice_fixture):
    w, c, p, k, jobs = panel(qtbot, nowe_szkice_fixture)
    source = replace(
        w.oferty[0],
        opis="",
        zdjecia=(),
        sekcje=(
            (
                ElementPodgladu("tekst", "<p>Opis z sekcji</p>"),
                ElementPodgladu("obraz", adres="https://images.example/sekcja.jpg"),
            ),
        ),
    )
    d = UstawieniaPaczekPresta(w, (source,), {}, k, p, p, lambda *a: jobs.append(a))
    qtbot.addWidget(d)
    assert "Opis z sekcji" in d.oferty[0].opis
    assert d.oferty[0].zdjecia == ("https://images.example/sekcja.jpg",)
    assert not d.wynik


def test_dwie_zakladki_w_osadzonym_panelu_i_jeden_postep(qtbot, nowe_szkice_fixture):
    w, c, p, k, jobs = panel(qtbot, nowe_szkice_fixture)
    root = w._parent_test
    box = QVBoxLayout(root)
    page = StronaPaczek(None, lambda *a: None, root, allegro_dostepne=True)
    box.addWidget(page)
    page._pokaz(w.oferty)
    page.centrum.czytaj_kontekst = lambda: (w, w.sesja)
    page.centrum.osadzenie.osadz(w)
    root.resize(1366, 768)
    root.show()
    tabs = page.findChild(QTabWidget, "kanalyPrzygotowania")
    assert tabs is not None and tabs.count() == 2
    assert [tabs.tabText(i) for i in range(2)] == ["Allegro", "PrestaShop"]
    tabs.setCurrentIndex(1)
    assert c.ustaw.isVisible()
    w._zadanie(lambda: None, lambda _: None, "Wysyłka do Allegro / PrestaShop")
    assert sum(x.isVisible() for x in root.findChildren(QProgressBar)) == 1
    wykonaj(jobs)
    page.centrum.osadzenie.zakoncz(w)
    assert c.stopka is None and not w.isVisible()
