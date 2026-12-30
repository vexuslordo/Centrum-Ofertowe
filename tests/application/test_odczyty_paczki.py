from contextlib import contextmanager
from threading import Barrier, Event, Lock

import pytest

from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.odczyty_paczki import odczytaj_partie


class API:
    @contextmanager
    def kontekst_odczytow(self, kontrola):
        yield


def test_trzy_zadania_rownolegle_a_wyniki_w_kolejnosci_wejsciowej():
    barrier = Barrier(3)
    lock = Lock()
    active = maximum = 0
    done = []

    def read(i):
        nonlocal active, maximum
        with lock:
            active += 1
            maximum = max(maximum, active)
        try:
            if i < 3:
                barrier.wait(timeout=5)
            return f"wynik-{i}"
        finally:
            with lock:
                active -= 1

    result = odczytaj_partie(
        API(), tuple(range(20)), read, lambda: False, lambda n, total, i: done.append((n, total, i))
    )
    assert result == tuple(f"wynik-{i}" for i in range(20))
    assert maximum == 3
    assert [n for n, _, _ in done] == list(range(1, 21))
    assert {i for _, _, i in done} == set(range(20))


def test_zatrzymanie_nie_kolejkuje_calej_paczki():
    barrier = Barrier(3)
    stop = Event()
    calls = []

    def read(i):
        calls.append(i)
        barrier.wait(timeout=5)
        stop.set()
        return i

    result = odczytaj_partie(API(), tuple(range(1000)), read, stop.is_set, lambda *a: None)
    assert sorted(calls) == [0, 1, 2]
    assert result[:3] == (0, 1, 2) and all(v is None for v in result[3:])


def test_blad_wspolny_przerywa_partie_bez_automatycznego_ponowienia():
    barrier = Barrier(3)
    calls = []

    def read(i):
        calls.append(i)
        barrier.wait(timeout=5)
        raise BladAllegro("LIMIT", "HTTP 429")

    with pytest.raises(BladAllegro, match="HTTP 429"):
        odczytaj_partie(API(), tuple(range(1000)), read, lambda: False, lambda *a: None)
    assert sorted(calls) == [0, 1, 2]


def test_niezadeklarowany_adapter_zachowuje_odczyty_sekwencyjne():
    calls = []
    result = odczytaj_partie(
        object(), (0, 1, 2), lambda i: calls.append(i) or i, lambda: False, lambda *a: None
    )
    assert result == (0, 1, 2) and calls == [0, 1, 2]


def test_przerwana_pozycja_nie_przesuwa_wyniku_innego_produktu(nowe_szkice_fixture, monkeypatch):
    from dataclasses import replace

    from vexlab.przypadki_uzycia.przygotowanie_paczki_allegro import przygotuj_paczke

    service, _, _, session, offer, settings = nowe_szkice_fixture
    offers = (offer, replace(offer, sku="DRUGI"))
    second = service.przygotuj(session, offers[1], settings)
    monkeypatch.setattr(
        "vexlab.przypadki_uzycia.przygotowanie_paczki_allegro.odczytaj_partie",
        lambda *a: (None, second),
    )
    results = przygotuj_paczke(
        service, session, offers, (settings, settings), (), (), lambda: True, lambda *a: None
    )
    assert results[0].oferta.sku == offer.sku and results[0].bledy
    assert results[1] is second and results[1].oferta.sku == "DRUGI"
