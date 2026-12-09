from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event

from tests.integration.test_powiazania_rozmow import serwis
from vexlab.przypadki_uzycia.allegro import KontoAllegro


def test_jeden_wlasciciel_wykluczen_i_jawne_przywrocenie(tmp_path):
    uc, api, repo, session, thread = serwis(tmp_path)
    uc.dopasuj_automatycznie(session, thread)
    uc.odlacz(session, thread, api.row.id)
    assert uc.dopasuj_automatycznie(session, thread).powiazania == ()
    other = replace(session, konto=KontoAllegro("inne-konto", "test"))
    assert len(uc.dopasuj_automatycznie(other, thread).powiazania) == 1
    assert uc.lista(session, thread) == ()
    uc.powiaz(session, thread, api.row.id)
    assert len(uc.dopasuj_automatycznie(session, thread).powiazania) == 1


def test_odlaczenie_w_trakcie_odczytu_wygrywa_z_pozniejszym_auto_zapisem(tmp_path):
    uc, api, repo, session, thread = serwis(tmp_path)
    uc.powiaz(session, thread, api.row.id)
    entered, resume = Event(), Event()
    original = api.szczegoly_zamowienia

    def delayed(s, ident):
        entered.set()
        assert resume.wait(5)
        return original(s, ident)

    api.szczegoly_zamowienia = delayed
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(uc.dopasuj_automatycznie, session, thread)
        try:
            assert entered.wait(5)
            uc.odlacz(session, thread, api.row.id)
        finally:
            resume.set()
        assert future.result(timeout=5).powiazania == ()
    assert uc.lista(session, thread) == ()
