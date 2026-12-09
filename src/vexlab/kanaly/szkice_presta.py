"""PrestaShop 1.6 Webservice: produkty active=0, ilość i zdjęcia."""

import re
import unicodedata
from decimal import Decimal, InvalidOperation
from typing import cast
from uuid import uuid4
from xml.etree.ElementTree import Element, ParseError, SubElement, tostring  # nosec B405

from defusedxml import ElementTree as XML  # type: ignore[import-untyped]
from defusedxml.common import DefusedXmlException  # type: ignore[import-untyped]

from vexlab.przypadki_uzycia.prestashop import BladPresta, KonfiguracjaPresta, PozycjaPresta
from vexlab.przypadki_uzycia.szkice_presta import (
    OfertaPresta,
    SlownikiOfertPresta,
    TransportZapisuPresta,
)


def _id(wartosc: str) -> str:
    if not re.fullmatch(r"[1-9][0-9]{0,9}", wartosc):
        raise BladPresta("ODPOWIEDZ", "Nieprawidłowe ID w odpowiedzi PrestaShop. Sprawdź wynik.")
    return wartosc


class SzkicePrestaAPI:
    def __init__(self, transport: TransportZapisuPresta):
        self.transport = transport

    def _xml(
        self,
        k: KonfiguracjaPresta,
        metoda: str,
        zasob: str,
        params: dict[str, str] | None = None,
        body: bytes = b"",
        typ: str = "application/xml",
    ) -> Element:
        k = k.sprawdz()
        if not k.sklep or not k.jezyk:
            raise BladPresta("WYBOR", "Wybierz sklep i język PrestaShop.")
        p = {"id_shop": k.sklep, "language": k.jezyk}
        p.update(params or {})
        r = self.transport.zadanie(k, metoda, zasob, p, body, typ)
        if r.status not in (200, 201):
            kod = (
                "SERWER"
                if r.status >= 500
                else "UPRAWNIENIA"
                if r.status in (401, 403)
                else "LIMIT"
                if r.status == 429
                else "HTTP"
            )
            raise BladPresta(
                kod,
                f"PrestaShop HTTP {r.status} ({metoda} {zasob}). "
                "Sprawdź uprawnienia i wynik; nie ponawiamy automatycznie zapisu.",
            )
        try:
            root = XML.fromstring(
                r.dane, forbid_dtd=True, forbid_entities=True, forbid_external=True
            )
            if root.tag != "prestashop":
                raise ValueError()
            return cast(Element, root)
        except (ParseError, DefusedXmlException, ValueError, RecursionError):
            raise BladPresta(
                "ODPOWIEDZ",
                "Nieprawidłowa odpowiedź XML PrestaShop. Przed ponowieniem sprawdź wynik.",
            ) from None

    def metadane(self, k: KonfiguracjaPresta) -> tuple[str, str]:
        sklep = self._xml(k, "GET", "shops/" + _id(k.sklep)).find("shop")
        if sklep is None or sklep.findtext("id") != k.sklep:
            raise BladPresta("SKLEP", "Nie potwierdzono kontekstu sklepu PrestaShop.")
        grupa = sklep.findtext("id_shop_group", "0")

        def wartosc(nazwa: str) -> str:
            root = self._xml(
                k,
                "GET",
                "configurations",
                {"filter[name]": f"[{nazwa}]", "display": "full", "limit": "0,1000"},
            )
            rows = root.find("configurations")
            if rows is None or len(rows) >= 1000:
                raise BladPresta("KONFIGURACJA", "Nie potwierdzono waluty/języka bazowego sklepu.")
            values: list[tuple[int, str]] = []
            for row in rows:
                if row.findtext("name") != nazwa:
                    raise BladPresta("KONFIGURACJA", "Sklep nie respektuje filtra konfiguracji.")
                shop = row.findtext("id_shop") or "0"
                group = row.findtext("id_shop_group") or "0"
                rank = (
                    2
                    if shop == k.sklep
                    else 1
                    if shop == "0" and group == grupa
                    else 0
                    if shop == group == "0"
                    else -1
                )
                if rank >= 0:
                    values.append((rank, row.findtext("value", "")))
            if not values:
                raise BladPresta("KONFIGURACJA", "Brak waluty lub języka bazowego sklepu.")
            rank = max(r for r, _ in values)
            result = {v for r, v in values if r == rank}
            if len(result) != 1:
                raise BladPresta("KONFIGURACJA", "Niejednoznaczna waluta lub język bazowy sklepu.")
            return _id(result.pop())

        lang = wartosc("PS_LANG_DEFAULT")
        cur = wartosc("PS_CURRENCY_DEFAULT")
        root = self._xml(k, "GET", "currencies/" + cur)
        currency = root.find("currency")
        if (
            currency is None
            or currency.findtext("id") != cur
            or currency.findtext("active", "1") != "1"
        ):
            raise BladPresta("WALUTA", "Nie potwierdzono aktywnej waluty bazowej sklepu.")
        iso = currency.findtext("iso_code", "")
        if not re.fullmatch(r"[A-Z]{3}", iso):
            raise BladPresta("WALUTA", "Nieprawidłowy kod waluty bazowej sklepu.")
        return iso, lang

    def slowniki(self, k: KonfiguracjaPresta) -> SlownikiOfertPresta:
        def pobierz(resource: str) -> tuple[PozycjaPresta, ...]:
            root = self._xml(k, "GET", resource, {"display": "[id,name,active]", "limit": "0,1000"})
            grupa = root.find(resource)
            if grupa is None:
                raise BladPresta("ODPOWIEDZ", "Brak słownika producentów lub podatków PrestaShop.")
            result = []
            for row in grupa:
                nazwa = row.find("name")
                text = nazwa.text if nazwa is not None else ""
                if nazwa is not None and len(nazwa):
                    text = next((x.text for x in nazwa if x.get("id") == k.jezyk), "")
                if row.findtext("active", "1") == "1":
                    result.append(PozycjaPresta(_id(row.findtext("id", "")), text or "Bez nazwy"))
            return tuple(result)

        waluta, jezyk = self.metadane(k)
        if jezyk != k.jezyk:
            raise BladPresta("JEZYK", "W Integracjach wybierz domyślny język sklepu: ID " + jezyk)
        return SlownikiOfertPresta(
            pobierz("manufacturers"), pobierz("tax_rule_groups"), waluta, jezyk
        )

    def znajdz(self, k: KonfiguracjaPresta, sku: str) -> tuple[str, ...]:
        if not re.fullmatch(r"[A-Za-z0-9._ /-]{1,32}", sku):
            raise BladPresta("DANE", "Nieprawidłowy SKU PrestaShop.")
        root = self._xml(
            k,
            "GET",
            "products",
            {"filter[reference]": f"[{sku}]", "display": "[id,reference]", "limit": "0,2"},
        )
        rows = root.find("products")
        if rows is None or len(rows) > 2:
            raise BladPresta("ODPOWIEDZ", "Nie potwierdzono wyszukiwania SKU PrestaShop.")
        if any((r.findtext("reference", "")).casefold() != sku.casefold() for r in rows):
            raise BladPresta(
                "ODPOWIEDZ", "Sklep nie respektuje filtra SKU. Nie utworzono produktu."
            )
        return tuple(_id(r.findtext("id", "")) for r in rows)

    @staticmethod
    def _produkt_xml(k: KonfiguracjaPresta, o: OfertaPresta) -> bytes:
        o.sprawdz()
        root = Element("prestashop")
        p = SubElement(root, "product")
        for name, value in {
            "active": "0",
            "id_shop_default": k.sklep,
            "id_category_default": o.kategoria,
            "id_manufacturer": o.producent,
            "id_tax_rules_group": o.podatek,
            "reference": o.sku,
            "ean13": o.ean,
            "price": format(Decimal(o.netto.replace(",", ".")), ".6f"),
            "minimal_quantity": "1",
            "available_for_order": "1",
            "show_price": "1",
            "advanced_stock_management": "0",
            "condition": "new",
            "visibility": "both",
        }.items():
            SubElement(p, name).text = value
        ascii_name = unicodedata.normalize("NFKD", o.tytul).encode("ascii", "ignore").decode()
        slug = re.sub(r"[^a-z0-9]+", "-", ascii_name.casefold()).strip("-")[:128] or "produkt"
        for name, value in {
            "name": o.tytul,
            "description": o.opis,
            "description_short": o.skrot,
            "link_rewrite": slug,
        }.items():
            SubElement(SubElement(p, name), "language", {"id": k.jezyk}).text = value
        assoc = SubElement(SubElement(p, "associations"), "categories")
        SubElement(SubElement(assoc, "category"), "id").text = o.kategoria
        return cast(bytes, tostring(root, encoding="utf-8", xml_declaration=True))

    def utworz(self, k: KonfiguracjaPresta, oferta: OfertaPresta) -> str:
        root = self._xml(k, "POST", "products", body=self._produkt_xml(k, oferta))
        return _id(root.findtext("product/id", ""))

    def potwierdz(
        self, k: KonfiguracjaPresta, ident: str, o: OfertaPresta, obrazy: tuple[str, ...] = ()
    ) -> bool:
        root = self._xml(k, "GET", "products/" + _id(ident))
        row = root.find("product")
        if row is None:
            return False
        if row.findtext("active") != "0":
            raise BladPresta(
                "AKTYWNOSC",
                "Sklep nie potwierdził active=0. Sprawdź produkt i automatyzacje sklepu.",
            )

        def lang(name: str) -> str:
            return next(
                (r.text or "" for r in row.findall(name + "/language") if r.get("id") == k.jezyk),
                "",
            )

        try:
            cena = Decimal(row.findtext("price", ""))
        except InvalidOperation:
            return False
        return (
            row.findtext("id") == ident
            and row.findtext("active") == "0"
            and row.findtext("reference") == o.sku
            and row.findtext("ean13", "") == o.ean
            and row.findtext("id_category_default") == o.kategoria
            and row.findtext("id_manufacturer", "0") == o.producent
            and row.findtext("id_tax_rules_group", "0") == o.podatek
            and cena.is_finite()
            and cena == Decimal(format(Decimal(o.netto.replace(",", ".")), ".6f"))
            and lang("name") == o.tytul
            and lang("description") == o.opis
            and lang("description_short") == o.skrot
            and set(obrazy) <= {x.text for x in row.findall("associations/images/image/id")}
        )

    def ilosc(self, k: KonfiguracjaPresta, ident: str, ilosc: int, tylko_sprawdz: bool) -> bool:
        params = {
            "filter[id_product]": f"[{_id(ident)}]",
            "filter[id_product_attribute]": "[0]",
            "display": "full",
            "limit": "0,2",
        }
        root = self._xml(k, "GET", "stock_availables", params)
        grupa = root.find("stock_availables")
        if grupa is None or len(grupa) != 1:
            raise BladPresta(
                "ILOSC",
                "Nie znaleziono jednoznacznego stanu magazynowego. Produkt pozostaje nieaktywny.",
            )
        row = grupa[0]
        if (
            row.findtext("id_product") != ident
            or row.findtext("id_product_attribute") != "0"
            or row.findtext("id_shop") != k.sklep
            or row.findtext("id_shop_group", "0") != "0"
            or row.findtext("depends_on_stock") != "0"
        ):
            raise BladPresta(
                "ILOSC",
                "Stan współdzielony lub zaawansowany. Nie zmieniono ilości; "
                "ustaw ją w panelu sklepu.",
            )
        if tylko_sprawdz:
            return row.findtext("quantity") == str(ilosc)
        body = Element("prestashop")
        stock = SubElement(body, "stock_available")
        for name in (
            "id",
            "id_product",
            "id_product_attribute",
            "id_shop",
            "id_shop_group",
            "depends_on_stock",
            "out_of_stock",
        ):
            SubElement(stock, name).text = row.findtext(name, "0")
        SubElement(stock, "quantity").text = str(ilosc)
        self._xml(
            k,
            "PUT",
            "stock_availables/" + _id(row.findtext("id", "")),
            body=tostring(body, encoding="utf-8", xml_declaration=True),
        )
        return self.ilosc(k, ident, ilosc, True)

    def zdjecie(self, k: KonfiguracjaPresta, ident: str, obraz: bytes) -> str:
        if not obraz.startswith(b"\xff\xd8") or len(obraz) > 8 * 1024 * 1024:
            raise BladPresta("ZDJECIE", "Zdjęcie musi być przygotowanym JPEG do 8 MiB.")
        boundary = "VexLab" + uuid4().hex
        body = (
            (
                f'--{boundary}\r\nContent-Disposition: form-data; name="image"; '
                'filename="zdjecie.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'
            ).encode()
            + obraz
            + f"\r\n--{boundary}--\r\n".encode()
        )
        root = self._xml(
            k,
            "POST",
            "images/products/" + _id(ident),
            body=body,
            typ="multipart/form-data; boundary=" + boundary,
        )
        return _id(root.findtext("image/id", ""))
