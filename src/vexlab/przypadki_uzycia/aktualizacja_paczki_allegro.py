"""Podgląd i potwierdzana aktualizacja istniejącej oferty danymi paczki."""

import json
from collections.abc import Callable
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
from typing import Protocol, cast

from vexlab.przypadki_uzycia.allegro import BladAllegro, CzasMonotoniczny, SesjaAllegro
from vexlab.przypadki_uzycia.duplikaty_allegro import (
    IstniejacaOferta,
    SprawdzDuplikatyAllegro,
    nazwa,
)
from vexlab.przypadki_uzycia.edycja_ofert_allegro import EdytujOfertyAllegro, skrot
from vexlab.przypadki_uzycia.nowe_szkice_allegro import NoweSzkiceAllegro, adres_zdjecia
from vexlab.przypadki_uzycia.paczki_ofert import ElementPodgladu, OfertaPodglad
from vexlab.przypadki_uzycia.weryfikacja_aktualizacji import odciski_pol
from vexlab.przypadki_uzycia.zapis_szkicu_allegro import (
    ProbaZapisu,
    PrzyjecieZapisu,
    RejestrZapisow,
)
from vexlab.przypadki_uzycia.zdjecia_ofert import lokalne_zdjecie

POLA = {
    "name": "Tytuł",
    "description": "Opis",
    "images": "Zdjęcia",
    "sellingMode": "Cena",
    "stock": "Ilość",
}


def json_pola(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


@dataclass(frozen=True)
class StanAktualizacji:
    ident: str
    konto: str
    sku: str
    status: str
    dane: str


@dataclass(frozen=True)
class PlanAktualizacji:
    baza: StanAktualizacji
    pola: str
    oferta: OfertaPodglad
    wybrane: frozenset[str]
    waluta: str
    ilosc: int

    @property
    def roznice(self) -> tuple[tuple[str, str, str], ...]:
        old, new = json.loads(self.baza.dane), json.loads(self.pola)
        return tuple((POLA[k], json_pola(old.get(k)), json_pola(v)) for k, v in new.items())

    def podglad(self, po: bool) -> OfertaPodglad:
        data = json.loads(self.baza.dane)
        if po:
            data.update(json.loads(self.pola))
        sections = []
        for section in (data.get("description") or {}).get("sections", []):
            elements = []
            for item in section.get("items", []):
                if item.get("type") == "TEXT" and isinstance(item.get("content"), str):
                    elements.append(ElementPodgladu("tekst", item["content"]))
                elif item.get("type") == "IMAGE" and isinstance(item.get("url"), str):
                    elements.append(ElementPodgladu("obraz", adres=item["url"]))
                else:
                    raise BladAllegro("PODGLAD", "Nieobsługiwany element opisu oferty.")
            sections.append(tuple(elements))
        price = (data.get("sellingMode") or {}).get("price") or {}
        return replace(
            self.oferta,
            tytul=str(data.get("name") or ""),
            sku=self.baza.sku,
            opis="",
            ean="",
            cena=str(price.get("amount") or ""),
            dopasowanie_tekst="",
            zdjecia=tuple(data.get("images") or ()),
            sekcje=tuple(sections),
            problemy=(),
        )


class APIAktualizacjiPaczki(Protocol):
    def odczytaj_aktualizacje(self, s: SesjaAllegro, ident: str) -> StanAktualizacji: ...
    def wyslij_zdjecie(self, s: SesjaAllegro, url: str) -> str: ...
    def zmien_szkic(
        self, s: SesjaAllegro, ident: str, pola: dict[str, object]
    ) -> PrzyjecieZapisu: ...
    def operacja_szkicu(self, s: SesjaAllegro, ident: str, operacja: str) -> bool: ...


class AktualizujPaczkeAllegro:
    def __init__(
        self,
        api: APIAktualizacjiPaczki,
        dopasowanie: SprawdzDuplikatyAllegro,
        rejestr: RejestrZapisow,
        czas: CzasMonotoniczny,
    ) -> None:
        self.api, self.dopasowanie, self.rejestr, self.czas = api, dopasowanie, rejestr, czas

    def kontekst(self, s: SesjaAllegro, aktualne: Callable[[], bool], zapis: bool = False) -> str:
        if self.czas.teraz() >= s.wygasa or not aktualne():
            raise BladAllegro(
                "KONTO",
                "Zatrzymano operację, zmieniono konto lub sesja wygasła. Pobierz podgląd ponownie.",
            )
        if zapis and (s.aplikacja is None or not s.aplikacja.zapis_szkicow):
            raise BladAllegro("UPRAWNIENIA", "Włącz zgodę na zapis ofert i połącz konto ponownie.")
        return skrot([s.srodowisko.value, s.konto.id])

    def kandydaci(
        self, s: SesjaAllegro, oferta: OfertaPodglad, aktualne: Callable[[], bool]
    ) -> tuple[IstniejacaOferta, ...]:
        self.kontekst(s, aktualne)
        return self.dopasowanie.sprawdz(s, (oferta,))[0]

    @staticmethod
    def automatyczny(oferta: OfertaPodglad, items: tuple[IstniejacaOferta, ...]) -> str:
        exact = [
            x.ident
            for x in items
            if nazwa(x.sku) == nazwa(oferta.sku) and x.status in {"ACTIVE", "INACTIVE"}
        ]
        return exact[0] if len(set(exact)) == 1 else ""

    def przygotuj(
        self,
        s: SesjaAllegro,
        oferta: OfertaPodglad,
        ident: str,
        wybrane: frozenset[str],
        waluta: str,
        ilosc: int,
        aktualne: Callable[[], bool],
        *,
        tylko_opublikowane: bool = False,
    ) -> PlanAktualizacji:
        account = self.kontekst(s, aktualne)
        if not wybrane or not wybrane <= POLA.keys():
            raise BladAllegro("POLA", "Wybierz pola aktualizacji.")
        if not ident.isascii() or not ident.isdigit() or len(ident) > 100:
            raise BladAllegro("ID", "Wybierz ofertę lub wpisz poprawne ID Allegro.")
        base = self.api.odczytaj_aktualizacje(s, ident)
        if (
            base.ident != ident
            or base.konto != account
            or base.status not in {"ACTIVE", "INACTIVE"}
        ):
            raise BladAllegro("KONTO", "Oferta nie jest aktywna lub szkicem na wybranym koncie.")
        if tylko_opublikowane and base.status != "ACTIVE":
            raise BladAllegro("STATUS", "Pominięto: oferta nie jest opublikowana na Allegro.")
        old = json.loads(base.dane)
        fields: dict[str, object] = {}
        if "name" in wybrane:
            title = oferta.tytul.strip()
            if not 12 <= len(title) <= 75 or len(title.split()) < 3:
                raise BladAllegro("TYTUL", "Tytuł wymaga 12–75 znaków i co najmniej 3 słów.")
            fields["name"] = title
        if "sellingMode" in wybrane:
            try:
                price = Decimal(oferta.cena.replace(",", "."))
                if (
                    not price.is_finite()
                    or not 0 < price <= Decimal("999999999")
                    or price != price.quantize(Decimal("0.01"))
                ):
                    raise ValueError("cena")
            except (InvalidOperation, ValueError):
                raise BladAllegro(
                    "CENA",
                    "Cena z paczki musi być dodatnia i mieć najwyżej dwa miejsca po przecinku.",
                ) from None
            mode = old.get("sellingMode") or {}
            previous = mode.get("price") or {}
            if mode.get("format") != "BUY_NOW" or previous.get("currency") != waluta:
                raise BladAllegro(
                    "WALUTA", "Aktualizacja ceny wymaga Kup teraz i tej samej waluty co oferta."
                )
            fields["sellingMode"] = {
                **mode,
                "price": {"amount": format(price, ".2f"), "currency": waluta},
            }
        if "stock" in wybrane:
            if type(ilosc) is not int or not 0 <= ilosc <= 10000000:
                raise BladAllegro("ILOSC", "Ilość musi wynosić 0–10 000 000.")
            fields["stock"] = {**(old.get("stock") or {}), "available": ilosc}
        urls = NoweSzkiceAllegro._zdjecia(oferta)
        if wybrane & {"images", "description"} and any(
            not (adres_zdjecia(u) or lokalne_zdjecie(u)) for u in urls
        ):
            raise BladAllegro("ZDJECIA", "Niepoprawny adres zdjęcia w paczce.")
        if "images" in wybrane:
            if len(oferta.zdjecia) > 16:
                raise BladAllegro("ZDJECIA", "Galeria przekracza 16 zdjęć.")
            # Opisowa paczka nie czyści istniejącej galerii, również przy zaznaczonych Zdjęciach.
            fields["images"] = list(dict.fromkeys(oferta.zdjecia or old.get("images") or ()))
        if "description" in wybrane:
            if not oferta.sekcje and not oferta.opis.strip():
                raise BladAllegro("OPIS", "Brak opisu w paczce; nie wyczyszczono oferty.")
            description = NoweSzkiceAllegro._opis(oferta, {u: u for u in urls})
            if len(json_pola(description).encode()) > 40000:
                raise BladAllegro("OPIS", "Opis przekracza 40 000 bajtów.")
            fields["description"] = description
        effective_description = json.loads(
            json_pola(fields.get("description", old.get("description")) or {})
        )
        description_urls = [
            item["url"]
            for section in effective_description.get("sections", [])
            for item in section["items"]
            if item.get("type") == "IMAGE"
        ]
        if "images" in fields:
            gallery = list(dict.fromkeys([*cast(list[str], fields["images"]), *description_urls]))
            if len(gallery) > 16:
                raise BladAllegro("ZDJECIA", "Galeria wraz ze zdjęciami opisu przekracza 16 zdjęć.")
            fields["images"] = gallery
        elif "description" in fields and any(
            u not in old.get("images", []) for u in description_urls
        ):
            raise BladAllegro(
                "OPIS", "Nowy opis zawiera zdjęcia spoza obecnej galerii. Wybierz także Zdjęcia."
            )
        fields = {k: v for k, v in fields.items() if old.get(k) != v}
        return PlanAktualizacji(base, json_pola(fields), oferta, wybrane, waluta, ilosc)

    def zapisz(self, s: SesjaAllegro, plan: PlanAktualizacji, aktualne: Callable[[], bool]) -> str:
        account = self.kontekst(s, aktualne, True)
        if plan.baza.konto != account:
            raise BladAllegro("KONTO", "Podgląd pochodzi z innego konta.")
        key = EdytujOfertyAllegro.klucz(s, plan.baza.ident)
        if self.rejestr.odczytaj(key):
            raise BladAllegro(
                "NIEZNANY", "Poprzedni zapis wymaga sprawdzenia wyniku. Nie ponawiaj."
            )
        valid = self.przygotuj(
            s, plan.oferta, plan.baza.ident, plan.wybrane, plan.waluta, plan.ilosc, aktualne
        )
        if valid != plan:
            raise BladAllegro(
                "KONFLIKT", "Dane planu lub oferta zmieniły się. Pobierz podgląd ponownie."
            )
        fields = json.loads(plan.pola)
        if not fields:
            return "Bez zmian"
        if not set(fields) <= POLA.keys():
            raise BladAllegro("POLA", "Niedozwolone pola aktualizacji.")
        # Zdjęcia przesyłamy dopiero po zatwierdzeniu podglądu, przed PATCH.
        urls: list[str] = list(fields.get("images", []))
        description = fields.get("description")
        if isinstance(description, dict):
            for section in description.get("sections", []):
                urls.extend(item["url"] for item in section["items"] if item.get("type") == "IMAGE")
        mapping = {}
        for url in dict.fromkeys(urls):
            self.kontekst(s, aktualne, True)
            mapping[url] = (
                url
                if url in json.loads(plan.baza.dane).get("images", [])
                else self.api.wyslij_zdjecie(s, url)
            )
        if "images" in fields:
            fields["images"] = [mapping[u] for u in fields["images"]]
        if isinstance(description, dict):
            for section in description.get("sections", []):
                for item in section["items"]:
                    if item.get("type") == "IMAGE":
                        item["url"] = mapping[item["url"]]
        self.kontekst(s, aktualne, True)
        if self.api.odczytaj_aktualizacje(s, plan.baza.ident) != plan.baza:
            raise BladAllegro(
                "KONFLIKT", "Oferta zmieniła się podczas przygotowania zdjęć. Pobierz podgląd."
            )
        expected = {**json.loads(plan.baza.dane), **fields}
        hashes = odciski_pol(expected)
        target = skrot(dict(hashes))
        self.rejestr.rozpocznij(key, ProbaZapisu(target, pola=hashes))
        try:
            self.kontekst(s, aktualne, True)
        except BladAllegro:
            self.rejestr.zakoncz(key)
            raise
        try:
            response = self.api.zmien_szkic(s, plan.baza.ident, fields)
        except BladAllegro as exc:
            if exc.kod in {"ODRZUCONO", "POLA", "KONTO", "WYGASLA", "UPRAWNIENIA"}:
                self.rejestr.zakoncz(key)
            raise
        if response.operacja:
            self.rejestr.operacja(key, ProbaZapisu(target, response.operacja, hashes))
        try:
            return self.sprawdz(s, plan.baza.ident, aktualne)
        except BladAllegro as exc:
            if exc.kod == "ODRZUCONO":
                raise
            raise BladAllegro(
                "NIEZNANY",
                "Wysłano aktualizację, ale nie potwierdzono wyniku. "
                "Nie ponawiaj zapisu; sprawdź wynik. " + str(exc),
            ) from None

    def sprawdz(
        self, s: SesjaAllegro, ident: str, aktualne: Callable[[], bool], *, szczegoly: bool = False
    ) -> str:
        account = self.kontekst(s, aktualne)
        key = EdytujOfertyAllegro.klucz(s, ident)
        attempt = self.rejestr.odczytaj(key)
        if attempt is None:
            return "Brak oczekującej aktualizacji"
        waiting = False
        if attempt.operacja:
            try:
                waiting = not self.api.operacja_szkicu(s, ident, attempt.operacja)
            except BladAllegro as exc:
                if exc.kod != "PRZETWARZANIE":
                    raise
                waiting = True
        if waiting:
            return "Sprawdź wynik" + (
                "\nAllegro nadal przetwarza aktualizację lub wymaga odczekania (Retry-After). "
                "Zmiany wysłano; nie ponawiaj zapisu."
                if szczegoly
                else ""
            )
        fresh = self.api.odczytaj_aktualizacje(s, ident)
        actual = json.loads(fresh.dane)
        differences: list[str] = []
        if attempt.pola:
            wanted = dict(attempt.pola)
            current = dict(odciski_pol(actual))
            if set(wanted) != set(current) or skrot(wanted) != attempt.cel:
                raise BladAllegro("REJESTR", "Niespójny zapis kontroli pól. Zachowano blokadę.")
            differences = [POLA.get(name, name) for name in wanted if wanted[name] != current[name]]
            matches = not differences
        else:
            matches = skrot(actual) == attempt.cel
        if fresh.konto != account or fresh.ident != ident or not matches:
            reason = (
                " Różniące się pola: " + ", ".join(differences) + "."
                if differences
                else " Starszy rejestr nie zawiera odcisków poszczególnych pól."
            )
            return "Sprawdź wynik" + (
                "\nNie potwierdzono zgodności odczytanych danych z wysłaną aktualizacją."
                + reason
                + " Zachowano blokadę ponownego zapisu. Sprawdź ofertę na Allegro "
                "i ponów wyłącznie odczyt wyniku."
                if szczegoly
                else ""
            )
        self.rejestr.zakoncz(key)
        return "Zaktualizowano"
