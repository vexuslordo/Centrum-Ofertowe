from dataclasses import replace

from vexlab.przypadki_uzycia.kontrola_zdjec_paczki import KontrolaZdjecPaczki
from vexlab.przypadki_uzycia.media import ZdjecieDane
from vexlab.przypadki_uzycia.podglad_zdjec import PodgladZdjec
from vexlab.rdzen.kontrakty import BladTechniczny


class Obrazy:
    def __init__(self):
        self.calls = []

    def pobierz_obraz(self, url):
        self.calls.append(url)
        if "bad" in url:
            raise BladTechniczny("Uszkodzony obraz")
        return ZdjecieDane(url, b"test", b"test")


def test_wspolne_zdjecie_kontrolowane_raz_i_blad_tylko_wlasciwych_pozycji(seria_szkicow_fixture):
    service, api, _, request, _ = seria_szkicow_fixture
    source = Obrazy()
    plans = tuple(
        replace(p, oferta=replace(p.oferta, sekcje=(), zdjecia=(url,)))
        for p, url in zip(
            request.plany,
            (
                "https://example.test/good.jpg",
                "https://example.test/bad.jpg",
                "https://example.test/bad.jpg",
            ),
            strict=True,
        )
    )
    progress = []
    result = KontrolaZdjecPaczki(PodgladZdjec(source)).sprawdz(
        plans, frozenset({0, 1, 2}), lambda: False, lambda *a: progress.append(a)
    )
    assert result[0] == plans[0]
    assert all("Zdjęcie 1:" in p.bledy[-1] for p in result[1:])
    assert len(source.calls) == 2 and progress[-1][:2] == (3, 3)
    assert "POST" not in api.calls


def test_zatrzymanie_nie_oznacza_niesprawdzonych_zdjec_jako_poprawne(seria_szkicow_fixture):
    _, _, _, request, _ = seria_szkicow_fixture
    source = Obrazy()
    result = KontrolaZdjecPaczki(PodgladZdjec(source)).sprawdz(
        request.plany, frozenset({1}), lambda: True, lambda *a: None
    )
    assert result[0] == request.plany[0] and result[2] == request.plany[2]
    assert "Nie ukończono" in result[1].bledy[-1] and not source.calls
