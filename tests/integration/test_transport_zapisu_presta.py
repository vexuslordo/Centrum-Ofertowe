"""Granice transportu Webservice — testy wyłącznie na atrapach."""

from base64 import b64encode
from dataclasses import replace
from io import BytesIO
from urllib.error import HTTPError, URLError

import pytest

from vexlab.adaptery.zapis_presta_http import HTTPSZapisPresta
from vexlab.kanaly.szkice_presta import SzkicePrestaAPI
from vexlab.przypadki_uzycia.prestashop import BladPresta, KonfiguracjaPresta, OdpowiedzPresta
from vexlab.przypadki_uzycia.szkice_presta import OfertaPresta, cena_netto_presta

K = KonfiguracjaPresta("https://sklep.example/", "a" * 32, "1", "1", "2")


@pytest.mark.parametrize(
    "method,path,params",
    [
        ("PUT", "products/12", {}),
        ("DELETE", "products/12", {}),
        ("POST", "products/12", {}),
        ("POST", "images/products/../12", {}),
        ("GET", "../products", {}),
        ("GET", "products", {"ws_key": "secret"}),
        ("POST", "stock_availables", {}),
    ],
)
def test_odrzuca_niedozwolony_zapis(method, path, params, monkeypatch):
    def forbidden(*args):
        pytest.fail("Nie wolno tworzyć transportu dla niedozwolonej operacji")

    monkeypatch.setattr("vexlab.adaptery.zapis_presta_http.build_opener", forbidden)
    with pytest.raises(BladPresta):
        HTTPSZapisPresta().zadanie(K, method, path, params)


def test_auth_w_naglowku_brak_proxy_i_przekierowan(monkeypatch):
    calls = []

    class Response(BytesIO):
        status = 201

    class Opener:
        def open(self, request, timeout):
            calls.append((request, timeout))
            return Response(b"<prestashop/>")

    def build(*handlers):
        assert handlers[0].proxies == {}
        assert (
            handlers[-1].redirect_request(None, None, 302, "", {}, "https://evil.example") is None
        )
        return Opener()

    monkeypatch.setattr("vexlab.adaptery.zapis_presta_http.build_opener", build)
    r = HTTPSZapisPresta().zadanie(K, "POST", "products", {"id_shop": "1"}, b"xml")
    request, timeout = calls[0]
    assert r.status == 201 and timeout == 30
    assert K.klucz not in request.full_url
    assert (
        request.get_header("Authorization")
        == "Basic " + b64encode((K.klucz + ":").encode()).decode()
    )
    assert request.data == b"xml" and len(calls) == 1


@pytest.mark.parametrize("error", ["sieć", "http"])
def test_transport_nie_ponawia_i_nie_ujawnia_odpowiedzi(monkeypatch, error):
    calls = []

    class Opener:
        def open(self, request, timeout):
            calls.append(request)
            if error == "http":
                raise HTTPError(request.full_url, 403, K.klucz, {}, BytesIO(b"secret"))
            raise URLError(K.klucz)

    monkeypatch.setattr("vexlab.adaptery.zapis_presta_http.build_opener", lambda *a: Opener())
    if error == "http":
        assert HTTPSZapisPresta().zadanie(K, "POST", "products", {}).dane == b""
    else:
        with pytest.raises(BladPresta) as exc:
            HTTPSZapisPresta().zadanie(K, "POST", "products", {})
        assert K.klucz not in str(exc.value)
    assert len(calls) == 1


@pytest.mark.parametrize(
    "body",
    [
        b"invalid",
        b'<!DOCTYPE x [<!ENTITY x SYSTEM "file:///etc/passwd">]><prestashop>&x;</prestashop>',
    ],
)
def test_nieprawidlowy_xml_i_encje_odrzucone(body):
    class Transport:
        def zadanie(self, *args):
            return OdpowiedzPresta(200, body)

    with pytest.raises(BladPresta):
        SzkicePrestaAPI(Transport()).znajdz(K, "SKU")


@pytest.mark.parametrize("price", ["NaN", "Infinity", "-1", "0", "1.0000001", "1e9999"])
def test_nieprawidlowe_ceny_odrzucone(price):
    o = OfertaPresta("SKU", "Tytuł", "", netto="10", waluta="PLN", kategoria="2")
    with pytest.raises(BladPresta):
        replace(o, netto=price).sprawdz()


@pytest.mark.parametrize(
    "zrodlo,brutto,vat,expected",
    [
        ("123,00", True, "23", "100.000000"),
        ("1 000", False, "23", "1000.000000"),
        ("100", True, "0", "100.000000"),
    ],
)
def test_jawne_przeliczenie_ceny(zrodlo, brutto, vat, expected):
    assert cena_netto_presta(zrodlo, brutto, vat) == expected


@pytest.mark.parametrize("price,vat", [("NaN", "23"), ("0", "23"), ("1", "-1")])
def test_przeliczenie_odrzuca_nieprawidlowe_dane(price, vat):
    with pytest.raises(BladPresta):
        cena_netto_presta(price, True, vat)
