"""Odnowienie poświadczeń zachowuje konfigurator; zmiana konta go blokuje."""

from dataclasses import replace

from tests.gui.test_allegro import panel_z_pamiecia, sesja
from tests.gui.test_osadzone_przygotowanie import osadzone as osadzone
from vexlab.przypadki_uzycia.allegro import KontoAllegro


def test_wczesne_odnowienie_nie_odlacza_konta_i_nie_powiela_zadan(qtbot):
    w, jobs = panel_z_pamiecia(qtbot)
    previous = sesja()
    w.sesja = previous
    w.zapamietane = True
    w.serwis.czas = previous.wygasa - 100
    changes, renewed = [], []
    w.stan.connect(changes.append)
    w.sesja_odnowiona.connect(lambda *a: renewed.append(a))
    w._waznosc()
    w._waznosc()
    assert len(jobs) == 1 and w.sesja is previous and not changes
    current = replace(previous, token="nowy-testowy", wygasa=9000)
    jobs[0][1](current)
    assert w.sesja is current and renewed == [(previous, current)]
    assert not changes and not w._odnawianie


def test_blad_sieci_zachowuje_wazna_sesje_i_odczekuje(qtbot):
    w, jobs = panel_z_pamiecia(qtbot)
    w.sesja = previous = sesja()
    w.zapamietane = True
    w.serwis.czas = previous.wygasa - 100
    w._waznosc()
    jobs[0][2]("SIEC", "Brak sieci")
    w._waznosc()
    assert len(jobs) == 1 and w.sesja is previous
    w.serwis.czas += 61
    w._waznosc()
    assert len(jobs) == 2


def test_odlaczenie_odrzuca_spoznione_odnowienie(qtbot):
    w, jobs = panel_z_pamiecia(qtbot)
    w.sesja = previous = sesja()
    w.zapamietane = True
    w.serwis.czas = previous.wygasa - 100
    w._waznosc()
    w.anuluj()
    jobs[0][1](replace(previous, token="nowy-testowy", wygasa=9000))
    assert w.sesja is None


def test_konfigurator_zachowuje_dane_i_odracza_token_do_konca_operacji(osadzone):
    _, w, api, jobs, _ = osadzone
    previous = w.sesja
    settings = dict(w.ustawienia)
    current = replace(previous, token="nowy-testowy", wygasa=previous.wygasa + 3600)
    w.trwa = True
    w.odnow_sesje(previous, current)
    assert w.sesja is previous and not w.nieaktualny and not w.stop.is_set()
    w.trwa = False
    w._przyciski()
    assert w.sesja is current and w.ustawienia == settings
    assert not jobs and "POST" not in api.calls


def test_inne_konto_nie_moze_kontynuowac_paczki(osadzone):
    _, w, _, _, _ = osadzone
    previous = w.sesja
    w.odnow_sesje(previous, replace(previous, konto=KontoAllegro("inne", "testowe")))
    assert w.nieaktualny and w.stop.is_set() and w.sesja is previous


def test_spozniony_timer_odnawia_bez_chwilowego_usuniecia_sesji(qtbot):
    w, jobs = panel_z_pamiecia(qtbot)
    w.sesja = previous = sesja()
    w.zapamietane = True
    w.serwis.czas = previous.wygasa + 1
    w._waznosc()
    assert w.sesja is previous and w._odnawianie
    jobs[0][1](replace(previous, token="nowy-testowy", wygasa=9000))
    assert w.sesja is not previous and w.sesja is not None


def test_odnowienie_innego_konta_odlacza_zamiast_podmieniac(qtbot):
    w, jobs = panel_z_pamiecia(qtbot)
    w.sesja = previous = sesja()
    w.zapamietane = True
    w.serwis.czas = previous.wygasa - 100
    renewed = []
    w.sesja_odnowiona.connect(lambda *a: renewed.append(a))
    w._waznosc()
    jobs[0][1](replace(previous, konto=KontoAllegro("inne", "testowe")))
    assert w.sesja is None and not renewed
