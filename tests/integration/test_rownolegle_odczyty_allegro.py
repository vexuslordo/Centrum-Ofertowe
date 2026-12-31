import json
from threading import Barrier, Event, Lock

import pytest

from vexlab.kanaly.nowe_szkice_allegro import NoweSzkiceAPI
from vexlab.przypadki_uzycia.allegro import BladAllegro, OdpowiedzAllegro
from vexlab.przypadki_uzycia.odczyty_paczki import KontrolaOdczytow, odczytaj_partie


class Transport:
    def __init__(self):
        self.calls = []
        self.lock = Lock()

    def wyslij(self, method, url, headers, body):
        with self.lock:
            self.calls.append((method, url))
        return OdpowiedzAllegro(
            200,
            json.dumps({"id": "123", "name": "Kategoria", "leaf": True, "parameters": []}).encode(),
        )


def test_wspolna_kategoria_pobiera_metadane_tylko_raz(nowe_szkice_fixture):
    s = nowe_szkice_fixture[3]
    transport = Transport()
    api = NoweSzkiceAPI(transport)
    start = Barrier(3)

    def read(i):
        if i < 3:
            start.wait(timeout=5)
        return api.nowy_produkt(s, "123")

    result = odczytaj_partie(api, tuple(range(12)), read, lambda: False, lambda *a: None)
    assert all(p.kategoria == "123" for p in result)
    assert len(transport.calls) == 2 and all(method == "GET" for method, _ in transport.calls)


def test_kontekst_odczytow_blokuje_post_i_po_wyjsciu_nie_zostaje_anulowanie(nowe_szkice_fixture):
    s = nowe_szkice_fixture[3]
    transport = Transport()
    api = NoweSzkiceAPI(transport)
    stop = Event()
    with api.kontekst_odczytow(KontrolaOdczytow(stop.is_set)):
        with pytest.raises(BladAllegro):
            api.utworz_szkic(s, {})
        stop.set()
        with pytest.raises(BladAllegro):
            api.nowy_produkt(s, "123")
    assert not transport.calls
    api.nowy_produkt(s, "123")
    assert len(transport.calls) == 2


@pytest.mark.parametrize(
    "status,kod", [(401, "AUTORYZACJA"), (403, "UPRAWNIENIA"), (429, "LIMIT"), (503, "HTTP")]
)
def test_limit_zatrzymuje_dalszy_get_takze_przy_zlapaniu_bledu_przez_dobor(
    nowe_szkice_fixture, status, kod
):
    s = nowe_szkice_fixture[3]
    transport = Transport()
    calls = []

    def limited(*args):
        calls.append(args[1])
        return OdpowiedzAllegro(status, b"{}")

    transport.wyslij = limited
    api = NoweSzkiceAPI(transport)
    kontrola = KontrolaOdczytow(lambda: False)
    with api.kontekst_odczytow(kontrola):
        with pytest.raises(BladAllegro):
            api.kategorie(s, "Testowy produkt")
        with pytest.raises(BladAllegro):
            api.kategorie(s, "Drugi produkt")
    assert len(calls) == 1 and kontrola.powod.kod == kod


def test_rzeczywisty_adapter_przygotowuje_paczke_rownolegle_bez_post(nowe_szkice_fixture):
    from dataclasses import replace
    from urllib.parse import urlsplit

    from vexlab.przypadki_uzycia.nowe_szkice_allegro import NoweSzkiceAllegro
    from vexlab.przypadki_uzycia.przygotowanie_paczki_allegro import przygotuj_paczke

    _, clock, registry, session, offer, settings = nowe_szkice_fixture
    barrier, lock = Barrier(3), Lock()
    active = peak = 0
    requests = []

    class Routing:
        def wyslij(self, method, url, headers, body):
            nonlocal active, peak
            assert method == "GET"
            path = urlsplit(url).path
            with lock:
                requests.append(url)
            if path == "/sale/products":
                with lock:
                    active += 1
                    peak = max(peak, active)
                barrier.wait(timeout=5)
                with lock:
                    active -= 1
                data = {"products": []}
            elif path == "/sale/matching-categories":
                raise AssertionError("Brak automatycznego doboru kategorii")
            elif path.endswith("/parameters"):
                data = {"parameters": []}
            else:
                data = {"id": path.rsplit("/", 1)[-1], "name": "Kategoria", "leaf": True}
            return OdpowiedzAllegro(200, json.dumps(data).encode())

    service = NoweSzkiceAllegro(NoweSzkiceAPI(Routing()), registry, clock)
    offers = tuple(
        replace(offer, sku=str(i), tytul=f"Testowy produkt do motocykla {i}") for i in range(3)
    )
    values = tuple(
        replace(
            settings, nowy=True, kategoria=str(123 + i), automatyczny=True, wartosci=(), zrodla=()
        )
        for i in range(len(offers))
    )
    result = przygotuj_paczke(
        service, session, offers, values, (), (), lambda: False, lambda *a: None
    )
    assert peak == 3 and requests
    assert not any("matching-categories" in url for url in requests)
    assert [p.oferta.sku for p in result] == ["0", "1", "2"]
    assert [p.produkt.kategoria for p in result] == ["123", "124", "125"]
    assert not any(p.bledy for p in result)
    assert not list(registry.katalog.glob("*.json"))  # Przygotowanie nie zapisuje prób wysyłki.


def test_wspolny_blad_przerywa_nawet_gdy_funkcja_zamienia_go_na_wynik_wiersza(nowe_szkice_fixture):
    s = nowe_szkice_fixture[3]
    calls = []

    class Awaria:
        def wyslij(self, method, url, headers, body):
            calls.append(url)
            return OdpowiedzAllegro(503, b"{}")

    api = NoweSzkiceAPI(Awaria())

    def read(i):
        try:
            api.kategorie(s, f"Testowy produkt {i}")
        except BladAllegro:
            return "Błąd danych pozycji"
        return "Gotowy"

    with pytest.raises(BladAllegro, match="HTTP 503"):
        odczytaj_partie(api, tuple(range(1000)), read, lambda: False, lambda *a: None)
    assert 1 <= len(calls) <= 3
