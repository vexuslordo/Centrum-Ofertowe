from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.adaptery.pamiec_przygotowania import PamiecPrzygotowaniaJSON
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.przypadki_uzycia.podglad_zdjec import PodgladZdjec
from vexlab.przypadki_uzycia.wznowienie_paczki import WznowieniePaczki
from vexlab.rdzen.kontrakty import BladTechniczny


def test_nowy_dialog_wznawia_dane_ale_nie_wysyla_ponownie(qtbot, nowe_szkice_fixture, tmp_path):
    first, jobs = panel(qtbot, nowe_szkice_fixture)
    memory = WznowieniePaczki(PamiecPrzygotowaniaJSON(tmp_path))
    first.wznowienie = memory
    first.ilosc.setValue(7)
    first.przygotuj()
    wykonaj(jobs)
    first.wyslij(False)  # Zapis punktu przed POST, jeszcze bez końcowego raportu.
    wykonaj(jobs)
    assert nowe_szkice_fixture[1].calls.count("POST") == 1
    second, jobs2 = panel(qtbot, nowe_szkice_fixture)
    second.wznowienie = WznowieniePaczki(PamiecPrzygotowaniaJSON(tmp_path))
    restored = []
    second.wczytaj_wznowienie(restored.append)
    wykonaj(jobs2)
    assert restored == [0] and second.ilosc.value() == 7
    assert second.wyniki[0].stan == "Wymaga sprawdzenia"
    assert not second.plany and not second._mozna_wyslac(0)
    second.przygotuj()
    wykonaj(jobs2)
    second.wyslij(True)
    wykonaj(jobs2)
    assert nowe_szkice_fixture[1].calls.count("POST") == 1
    first.wznowienie = second.wznowienie = None


def test_zamykanie_zapisuje_zmiany_a_awaria_nie_zamyka_dialogu(
    qtbot, nowe_szkice_fixture, tmp_path, monkeypatch
):
    first, jobs = panel(qtbot, nowe_szkice_fixture)
    first.wznowienie = WznowieniePaczki(PamiecPrzygotowaniaJSON(tmp_path))
    first.ilosc.setValue(19)
    first.reject()
    assert first.trwa and first.isVisible()
    jobs[-1][2]("ROBOCZE", "Błąd dysku")
    assert first.isVisible() and "Błąd dysku" in first.info.text()
    first.reject()
    wykonaj(jobs)
    assert not first.isVisible()
    state = first.wznowienie.odczytaj(first.sesja, first._zrodlo_wznowienia, first.serwis)
    assert state.ilosc == 19
    first.wznowienie = None


def test_wznowione_odrzucenie_wymaga_poprawy(qtbot, nowe_szkice_fixture, tmp_path):
    first, jobs = panel(qtbot, nowe_szkice_fixture)
    first.wznowienie = WznowieniePaczki(PamiecPrzygotowaniaJSON(tmp_path))
    first.wyniki = (WynikTworzenia(first.oferty[0].sku, "Odrzucono", "HTTP 422. Popraw parametr"),)
    first.zapisz_wznowienie(3)
    wykonaj(jobs)
    second, jobs2 = panel(qtbot, nowe_szkice_fixture)
    second.wznowienie = first.wznowienie
    second.wczytaj_wznowienie(lambda _: None)
    wykonaj(jobs2)
    second.przygotuj()
    wykonaj(jobs2)
    assert second.wyniki[0].stan == "Odrzucono" and not second._mozna_wyslac(0)
    first.wznowienie = second.wznowienie = None


def test_kontrola_zdjec_blokuje_post_uszkodzonego_obrazu(qtbot, nowe_szkice_fixture):
    first, jobs = panel(qtbot, nowe_szkice_fixture)

    class Uszkodzone:
        def pobierz_obraz(self, url):
            raise BladTechniczny("Niepoprawny plik")

    first.obrazy.serwis = PodgladZdjec(Uszkodzone())
    first.przygotuj()
    wykonaj(jobs)
    assert "Zdjęcie 1:" in first.wyniki[0].komunikat
    assert not first._mozna_wyslac(0)
    first.wyslij(False)
    wykonaj(jobs)
    assert "POST" not in nowe_szkice_fixture[1].calls
