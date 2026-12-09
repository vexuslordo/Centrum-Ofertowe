from dataclasses import replace

import pytest

from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.przypadki_uzycia.seria_szkicow_allegro import WyslijSerieSzkicow
from vexlab.przypadki_uzycia.sprawdzanie_wynikow_szkicow import (
    SprawdzWynikiSzkicow,
    ZlecenieOdczytuSzkicow,
)


@pytest.fixture
def sent(seria_szkicow_fixture):
    service, api, repo, request, observer = seria_szkicow_fixture
    results = WyslijSerieSzkicow(service, None, None).wykonaj(request, observer)
    api.calls.clear()
    return service, api, repo, ZlecenieOdczytuSzkicow(request.sesja, request.plany, (2,), results)


def run(reader, request, stop=lambda: False, stale=lambda: False, progress=lambda *a: None):
    return SprawdzWynikiSzkicow(reader).wykonaj(
        request, stop=stop, nieaktualne=stale, postep=progress
    )


def test_sprawdza_tylko_wybrane_i_nie_zmienia_rejestru(sent):
    service, api, repo, request = sent
    before = {p.name: p.read_bytes() for p in repo.katalog.glob("*.json")}
    seen, progress = [], []

    class ReadOnly:
        def sprawdz(self, s, p):
            seen.append(p.oferta.sku)
            return service.sprawdz(s, p)

        def __getattr__(self, name):
            pytest.fail("Port odczytu nie udostępnia " + name)

    report = run(ReadOnly(), request, progress=lambda *a: progress.append(a))
    assert seen == [request.plany[2].oferta.sku]
    assert [i for i, _ in report.aktualizacje] == [2] and report.wybranych == 1
    assert report.aktualizacje[0][1].ident == request.poprzednie[2].ident
    assert progress == [(0, 1, seen[0]), (1, 1, seen[0])]
    assert api.calls == ["GET"]
    assert {p.name: p.read_bytes() for p in repo.katalog.glob("*.json")} == before


@pytest.mark.parametrize("indices", [(), (-1,), (3,), (0, 0), (False,), ("1",)])
def test_nieprawidlowy_zakres_nie_robi_odczytu(sent, indices):
    service, api, _, request = sent
    with pytest.raises(BladAllegro):
        run(service, replace(request, indeksy=indices))
    assert not api.calls


@pytest.mark.parametrize("variant", ["konto", "srodowisko", "sku", "plan"])
def test_caly_zakres_jest_sprawdzany_przed_pierwszym_zadaniem(sent, variant):
    service, api, _, request = sent
    plans, previous = list(request.plany), list(request.poprzednie)
    if variant == "konto":
        plans[2] = replace(plans[2], konto="inne")
    elif variant == "srodowisko":
        plans[2] = replace(plans[2], srodowisko="inne")
    elif variant == "sku":
        previous[2] = replace(previous[2], sku="INNY")
    else:
        plans[2] = replace(plans[2], bledy=("Popraw plan",))
    with pytest.raises(BladAllegro):
        run(
            service,
            replace(request, indeksy=(0, 2), plany=tuple(plans), poprzednie=tuple(previous)),
        )
    assert not api.calls


def test_anulowanie_zachowuje_niesprawdzone_pozycje(sent):
    service, api, _, request = sent
    stopped = False

    class Reader:
        def sprawdz(self, s, p):
            nonlocal stopped
            result = service.sprawdz(s, p)
            stopped = True
            return result

    request = replace(request, indeksy=(0, 2))
    report = run(Reader(), request, stop=lambda: stopped)
    assert [i for i, _ in report.aktualizacje] == [0] and report.zatrzymano
    assert api.calls == ["GET"]
    assert not run(service, request, stop=lambda: True).aktualizacje
    assert api.calls == ["GET"]


def test_zmiana_sesji_podczas_odczytu_nie_przekazuje_biezacego_wyniku(sent):
    service, api, _, request = sent
    stale = False

    class Reader:
        def sprawdz(self, s, p):
            nonlocal stale
            value = service.sprawdz(s, p)
            stale = True
            return value

    report = run(Reader(), request, stale=lambda: stale)
    assert not report.aktualizacje and "sesję" in report.zatrzymano
    assert api.calls == ["GET"]


def test_blad_wspolny_zatrzymuje_pozostale_i_zachowuje_id(sent):
    _, api, _, request = sent
    calls = []

    class Reader:
        def sprawdz(self, s, p):
            calls.append(p.oferta.sku)
            raise BladAllegro("UPRAWNIENIA", "HTTP 403. Brak zgody")

    request = replace(request, indeksy=(0, 2))
    report = run(Reader(), request)
    assert len(calls) == 1 and len(report.aktualizacje) == 1
    i, result = report.aktualizacje[0]
    assert i == 0 and result.ident == request.poprzednie[0].ident
    assert result.stan == "Wymaga sprawdzenia" and report.zatrzymano
    assert not api.calls


def test_roznica_danych_jednego_szkicu_nie_zatrzymuje_reszty(sent):
    service, api, _, request = sent
    api.wyniki[request.plany[0].oferta.sku]["name"] = "HTTP 403 w nazwie produktu"
    report = run(service, replace(request, indeksy=(0, 2)))
    assert len(report.aktualizacje) == 2 and not report.zatrzymano
    first = report.aktualizacje[0][1]
    assert first.odczytany_szkic and first.ident == request.poprzednie[0].ident
    assert report.aktualizacje[1][1].stan == "Utworzono szkic"
    assert api.calls == ["GET", "GET"]


def test_brak_rejestru_nie_gubi_znanego_id_i_blokady(sent):
    _, _, _, request = sent

    class Reader:
        def sprawdz(self, s, p):
            return WynikTworzenia(p.oferta.sku, "Nie wysłano", "Brak rejestru próby")

    report = run(Reader(), request)
    result = report.aktualizacje[0][1]
    assert result.ident == request.poprzednie[2].ident and result.stan == "Wymaga sprawdzenia"
    assert "blokadę" in result.komunikat
    previous = list(request.poprzednie)
    previous[2] = WynikTworzenia(request.plany[2].oferta.sku, "Odrzucono", "Popraw EAN")
    report = run(Reader(), replace(request, poprzednie=tuple(previous)))
    assert report.aktualizacje[0][1] is previous[2]


def test_wynik_innego_sku_nie_nadpisuje_pozycji(sent):
    _, _, _, request = sent

    class Reader:
        def sprawdz(self, s, p):
            return WynikTworzenia("NIE-TEN-SKU", "Utworzono szkic", "", "999")

    report = run(Reader(), request)
    i, result = report.aktualizacje[0]
    assert i == 2 and result.sku == request.poprzednie[2].sku
    assert result.ident == request.poprzednie[2].ident and result.stan == "Wymaga sprawdzenia"
