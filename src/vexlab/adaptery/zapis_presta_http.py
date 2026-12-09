"""Webservice wybranego sklepu: bez redirectów, aktywacji i automatycznych ponowień."""

import re
from base64 import b64encode
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPSHandler, ProxyHandler, Request, build_opener

from vexlab.adaptery.prestashop_http import BezPrzekierowan
from vexlab.przypadki_uzycia.prestashop import BladPresta, KonfiguracjaPresta, OdpowiedzPresta


class HTTPSZapisPresta:
    def zadanie(
        self,
        k: KonfiguracjaPresta,
        metoda: str,
        zasob: str,
        parametry: dict[str, str],
        dane: bytes = b"",
        typ: str = "application/xml",
    ) -> OdpowiedzPresta:
        k = k.sprawdz()
        odczyt = re.fullmatch(
            r"products(?:/[1-9][0-9]{0,9})?|stock_availables(?:/[1-9][0-9]{0,9})?|manufacturers|tax_rule_groups|shops/[1-9][0-9]{0,9}|currencies/[1-9][0-9]{0,9}|configurations",
            zasob,
        )
        zapis = (
            metoda == "POST"
            and (zasob == "products" or re.fullmatch(r"images/products/[1-9][0-9]{0,9}", zasob))
        ) or (metoda == "PUT" and re.fullmatch(r"stock_availables/[1-9][0-9]{0,9}", zasob))
        if not ((metoda == "GET" and odczyt) or zapis):
            raise BladPresta("ZASOB", "Niedozwolony zasób zapisu PrestaShop.")
        allowed = {
            "id_shop",
            "language",
            "display",
            "limit",
            "filter[reference]",
            "filter[name]",
            "filter[id_product]",
            "filter[id_product_attribute]",
        }
        if not set(parametry) <= allowed or len(dane) > 10 * 1024 * 1024:
            raise BladPresta("ZASOB", "Niedozwolone parametry Webservice.")
        url = k.adres + "api/" + zasob + "?" + urlencode(parametry)
        auth = b64encode((k.klucz + ":").encode()).decode("ascii")
        request = Request(
            url,
            data=dane if metoda != "GET" else None,
            method=metoda,
            headers={
                "Authorization": "Basic " + auth,
                "Accept": "application/xml",
                "Content-Type": typ,
                "User-Agent": "VexLab",
            },
        )
        opener = build_opener(ProxyHandler({}), HTTPSHandler(), BezPrzekierowan())
        try:
            with opener.open(request, timeout=30) as response:
                body = response.read(12 * 1024 * 1024 + 1)
                if len(body) > 12 * 1024 * 1024:
                    raise BladPresta(
                        "ODPOWIEDZ",
                        "Odpowiedź sklepu jest zbyt duża; przed ponowieniem sprawdź wynik.",
                    )
                return OdpowiedzPresta(response.status, body)
        except HTTPError as exc:
            status = exc.code
            exc.close()
            return OdpowiedzPresta(status, b"")
        except (URLError, OSError, ValueError):
            raise BladPresta(
                "SIEC",
                "Brak potwierdzenia odpowiedzi PrestaShop. Nie ponawiaj POST; sprawdź wynik.",
            ) from None
