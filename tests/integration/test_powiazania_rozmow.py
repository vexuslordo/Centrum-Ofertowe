from dataclasses import replace
from urllib.parse import parse_qs, urlsplit
from uuid import UUID

import pytest

from tests.integration.test_zamowienia_allegro import Czas, Transport, raw, sesja
from vexlab.adaptery.powiazania_rozmow_sqlite import PowiazaniaRozmowSQLite
from vexlab.kanaly.zamowienia_allegro import ZamowieniaAllegroAPI, mapuj_zamowienie
from vexlab.przypadki_uzycia.allegro import BladAllegro, KontoAllegro, SrodowiskoAllegro
from vexlab.przypadki_uzycia.powiazania_rozmow import PowiazZamowienieRozmowy
from vexlab.przypadki_uzycia.wiadomosci_allegro import WatekAllegro
from vexlab.przypadki_uzycia.zamowienia_allegro import StronaZamowien
from vexlab.rdzen.kontrakty import BladTechniczny


class API:
    def __init__(self):
        d = raw()
        d["buyer"]["id"] = "buyer-test-1"
        self.row = mapuj_zamowienie(d)
        self.calls = []

    def zamowienia_klienta(self, s, login, offset):
        self.calls.append((s.konto.id, login, offset))
        return StronaZamowien((self.row,), 1)

    def szczegoly_zamowienia(self, s, ident):
        self.calls.append((s.konto.id, ident))
        return self.row


def serwis(tmp_path):
    api = API()
    repo = PowiazaniaRozmowSQLite(tmp_path / "wiadomosci" / "powiazania.sqlite3")
    uc = PowiazZamowienieRozmowy(api, repo, Czas())
    s = sesja()
    s = replace(s, aplikacja=replace(s.aplikacja, odczyt_wiadomosci=True))
    return uc, api, repo, s, WatekAllegro("thread-1", "kupujacy_testowy", True, "")


def test_trwale_powiazanie_bez_kopii_zamowien_i_izolacja(tmp_path):
    uc, api, repo, s, w = serwis(tmp_path)
    assert uc.lista(s, w) == () and not repo.plik.exists()
    assert uc.kandydaci(s, w).pozycje == (api.row,)
    uc.powiaz(s, w, api.row.id)
    uc.powiaz(s, w, api.row.id)
    fresh = PowiazZamowienieRozmowy(api, PowiazaniaRozmowSQLite(repo.plik), Czas())
    assert len(fresh.lista(s, w)) == 1
    assert fresh.lista(s, w)[0].kupujacy == "buyer-test-1"
    for other in (
        replace(s, konto=KontoAllegro("inne", "test")),
        replace(s, srodowisko=SrodowiskoAllegro.PRODUKCJA),
    ):
        assert fresh.lista(other, w) == ()
    assert fresh.lista(s, replace(w, id="thread-2")) == ()
    assert fresh.lista(s, replace(w, login="inny")) == ()
    data = repo.plik.read_bytes()
    for value in (b"kupujacy_testowy", b"123.00", b"Dostawa testowa", b"fixture"):
        assert value not in data
    fresh.odlacz(s, w, api.row.id)
    assert fresh.lista(s, w) == ()


@pytest.mark.parametrize("mode", ["login", "buyer", "id", "scope", "expired", "changed"])
def test_nie_zapisuje_niepotwierdzonego_powiazania(tmp_path, mode):
    uc, api, repo, s, w = serwis(tmp_path)
    ident = api.row.id
    if mode == "login":
        api.row = replace(api.row, kupujacy="inny")
    if mode == "buyer":
        api.row = replace(api.row, kupujacy_id="")
    if mode == "id":
        api.row = replace(api.row, id=str(UUID(int=2)))
    if mode == "scope":
        s = replace(s, aplikacja=replace(s.aplikacja, odczyt_zamowien=False))
    if mode == "expired":
        s = replace(s, wygasa=0)
    if mode == "changed":
        uc.powiaz(s, w, ident)
        api.row = replace(api.row, kupujacy_id="other-buyer")
    with pytest.raises(BladAllegro):
        uc.powiaz(s, w, ident)
    assert len(repo.lista(uc.kontekst(replace(s, wygasa=10000), w))) == (
        1 if mode == "changed" else 0
    )


def test_lista_cudzego_klienta_i_nieprawidlowy_id_bez_zapisu(tmp_path):
    uc, api, repo, s, w = serwis(tmp_path)
    api.row = replace(api.row, kupujacy="inny")
    with pytest.raises(BladAllegro):
        uc.kandydaci(s, w)
    with pytest.raises(BladAllegro):
        uc.powiaz(s, w, "../inne")
    assert not repo.plik.exists()


def test_kanal_filtruje_po_loginie_bez_skanu_konta():
    t = Transport()
    api = ZamowieniaAllegroAPI(t)
    assert api.zamowienia_klienta(sesja(), "kupujacy_testowy", 20).razem == 1
    query = parse_qs(urlsplit(t.calls[0][1]).query)
    assert query == {"buyer.login": ["kupujacy_testowy"], "offset": ["20"], "limit": ["20"]}
    assert t.calls[0][0] == "GET"


def test_uszkodzona_baza_nie_zastepowana(tmp_path):
    uc, api, repo, s, w = serwis(tmp_path)
    repo.plik.parent.mkdir()
    repo.plik.write_bytes(b"broken-catalog")
    with pytest.raises(BladTechniczny):
        uc.powiaz(s, w, api.row.id)
    assert repo.plik.read_bytes() == b"broken-catalog"
