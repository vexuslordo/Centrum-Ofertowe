from contextlib import contextmanager
from dataclasses import replace
from threading import Barrier

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj


def test_gui_zachowuje_wlasciwe_wiersze_po_rownoleglym_przygotowaniu(qtbot, nowe_szkice_fixture):
    api, offer = nowe_szkice_fixture[1], nowe_szkice_fixture[4]
    barrier = Barrier(3)
    original = api.produkt_szkicu

    @contextmanager
    def kontekst(kontrola):
        yield

    def product(*args):
        barrier.wait(timeout=5)
        return original(*args)

    api.kontekst_odczytow = kontekst
    api.produkt_szkicu = product
    offers = tuple(replace(offer, sku=str(i)) for i in range(3))
    w, jobs = panel(qtbot, nowe_szkice_fixture, offers)
    w.przygotuj()
    wykonaj(jobs)
    assert [p.oferta.sku for p in w.plany] == ["0", "1", "2"]
    assert [r.sku for r in w.wyniki] == ["0", "1", "2"]
    assert all(w._mozna_wyslac(i) for i in range(3))
    assert "POST" not in api.calls
