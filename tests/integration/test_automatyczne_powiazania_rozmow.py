from dataclasses import replace
from uuid import UUID

import pytest

from tests.integration.test_powiazania_rozmow import serwis
from vexlab.adaptery.powiazania_rozmow_sqlite import PowiazaniaRozmowSQLite
from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.powiazania_rozmow import PowiazanieZamowienia, PowiazZamowienieRozmowy
from vexlab.przypadki_uzycia.zamowienia_allegro import StronaZamowien
from vexlab.rdzen.kontrakty import BladTechniczny


def dwa_zamowienia(tmp_path):
    uc, api, repo, session, row = serwis(tmp_path)
    orders = (api.row, replace(api.row, id=str(UUID(int=2))))
    api.zamowienia_klienta = lambda s, login, offset: StronaZamowien(orders, 2)
    api.szczegoly_zamowienia = lambda s, ident: next(o for o in orders if o.id == ident)
    return uc, api, repo, session, row, orders


def test_automatyczne_powiazania_sa_trwale_i_idempotentne(tmp_path):
    uc, api, repo, session, row, orders = dwa_zamowienia(tmp_path)
    result = uc.dopasuj_automatycznie(session, row)
    assert result.strona.pozycje == orders and len(result.powiazania) == 2
    fresh = PowiazZamowienieRozmowy(api, PowiazaniaRozmowSQLite(repo.plik), uc.czas)
    assert fresh.lista(session, row) == result.powiazania
    assert fresh.dopasuj_automatycznie(session, row).powiazania == result.powiazania
    assert fresh.lista(replace(session, konto=replace(session.konto, id="inne")), row) == ()
    assert fresh.lista(session, replace(row, login="inny")) == ()


@pytest.mark.parametrize("mode", ["login", "buyer", "empty", "id", "http"])
def test_blad_drugiego_zamowienia_nie_zapisuje_pierwszego(tmp_path, mode):
    uc, api, repo, session, row, orders = dwa_zamowienia(tmp_path)

    def szczegoly(s, ident):
        if ident == orders[0].id:
            return orders[0]
        if mode == "http":
            raise BladAllegro("HTTP", "Błąd testowy")
        fields = {
            "login": {"kupujacy": "inny"},
            "buyer": {"kupujacy_id": "inny-id"},
            "empty": {"kupujacy_id": ""},
            "id": {"id": orders[0].id},
        }
        return replace(orders[1], **fields[mode])

    api.szczegoly_zamowienia = szczegoly
    with pytest.raises(BladAllegro):
        uc.dopasuj_automatycznie(session, row)
    assert not repo.plik.exists()


def test_blad_zapisu_paczki_jest_atomowy(tmp_path):
    uc, api, repo, session, row, orders = dwa_zamowienia(tmp_path)
    with repo._conn() as conn:
        conn.execute(
            "CREATE TRIGGER awaria BEFORE INSERT ON powiazania "
            "WHEN NEW.zamowienie = '" + orders[1].id + "' "
            "BEGIN SELECT RAISE(ABORT, 'test'); END"
        )
    with pytest.raises(BladTechniczny):
        uc.dopasuj_automatycznie(session, row)
    assert uc.lista(session, row) == ()


def test_sprzeczny_zapis_i_wylaczone_uprawnienia_nie_zmieniaja_relacji(tmp_path):
    uc, api, repo, session, row, orders = dwa_zamowienia(tmp_path)
    k = uc.kontekst(session, row)
    repo.zapisz(k, PowiazanieZamowienia(str(UUID(int=3)), "stary-id"))
    before = repo.lista(k)
    with pytest.raises(BladAllegro):
        uc.dopasuj_automatycznie(session, row)
    assert repo.lista(k) == before
    denied = replace(session, aplikacja=replace(session.aplikacja, odczyt_zamowien=False))
    with pytest.raises(BladAllegro):
        uc.dopasuj_automatycznie(denied, row)
    assert repo.lista(k) == before
