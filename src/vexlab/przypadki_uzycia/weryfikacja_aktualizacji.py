"""Odciski pól zapisu; metadane odczytu nie są treścią aktualizacji."""

import re
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit

from vexlab.przypadki_uzycia.edycja_ofert_allegro import skrot


def _obraz(value: object) -> object:
    url = value.get("url") if isinstance(value, dict) else value
    if not isinstance(url, str):
        return url
    try:
        parsed = urlsplit(url)
    except ValueError:
        return url
    if parsed.scheme == "https" and parsed.hostname in {
        "a.allegroimg.com",
        "a.allegroimg.allegrosandbox.pl",
    }:
        match = re.fullmatch(
            r"/(?:original|s[0-9]{1,5})/([a-f0-9]{6})/([a-f0-9]{26})(?:/[^/]*)?", parsed.path
        )
        if match:
            return [parsed.hostname, match[1] + match[2]]
    return url


def _opis(value: object) -> object:
    if not isinstance(value, dict) or not isinstance(value.get("sections"), list):
        return value
    sections = []
    for section in value["sections"]:
        if not isinstance(section, dict) or not isinstance(section.get("items"), list):
            return value
        items = []
        for item in section["items"]:
            if not isinstance(item, dict):
                return value
            if item.get("type") == "TEXT" and isinstance(item.get("content"), str):
                items.append(["TEXT", item["content"].replace("\r\n", "\n").strip()])
            elif item.get("type") == "IMAGE":
                items.append(["IMAGE", _obraz(item.get("url"))])
            else:
                return value
        sections.append(items)
    return sections


def _produkt(value: object) -> object:
    if not isinstance(value, list):
        return value
    result = []
    for part in value:
        if not isinstance(part, dict) or not isinstance(part.get("product"), dict):
            return value
        row = {
            k: part.get(k)
            for k in (
                "quantity",
                "responsiblePerson",
                "responsibleProducer",
                "safetyInformation",
                "marketedBeforeGPSRObligation",
            )
        }
        row["product"] = {"id": part["product"].get("id")}
        for name in ("responsiblePerson", "responsibleProducer"):
            reference = row.get(name)
            if isinstance(reference, dict):
                row[name] = {"id": reference.get("id")}
        result.append(row)
    return result


def odciski_pol(data: dict[str, object]) -> tuple[tuple[str, str], ...]:
    """Treść, kolejność i chronione powiązania; wyłącznie skróty w rejestrze."""
    values = {
        key: data.get(key)
        for key in (
            "id",
            "name",
            "external",
            "category",
            "delivery",
            "location",
            "afterSalesServices",
            "taxSettings",
            "payments",
        )
    }
    values["description"] = _opis(data.get("description"))
    images = data.get("images")
    values["images"] = [_obraz(image) for image in images] if isinstance(images, list) else images
    mode = data.get("sellingMode")
    if isinstance(mode, dict) and isinstance(mode.get("price"), dict):
        price = {key: mode["price"].get(key) for key in ("amount", "currency")}
        try:
            number = Decimal(str(price.get("amount")))
            if number.is_finite() and abs(number.adjusted()) <= 12:
                price["amount"] = format(number.normalize(), "f")
        except InvalidOperation:
            pass
        values["sellingMode"] = {"format": mode.get("format"), "price": price}
    else:
        values["sellingMode"] = mode
    stock = data.get("stock")
    values["stock"] = (
        {"available": stock.get("available"), "unit": stock.get("unit", "UNIT")}
        if isinstance(stock, dict)
        else stock
    )
    publication = data.get("publication")
    values["publication"] = (
        {"status": publication.get("status")} if isinstance(publication, dict) else publication
    )
    values["productSet"] = _produkt(data.get("productSet"))
    return tuple((name, skrot(value)) for name, value in sorted(values.items()))
