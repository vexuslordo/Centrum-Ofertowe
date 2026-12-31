"""Plan, walidacja i jawne tworzenie INACTIVE; bez publikacji i lokalnych Produktów."""

import json
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from typing import Protocol, cast
from urllib.parse import urlsplit
from uuid import UUID, uuid4

from vexlab.domena.produkt import NieprawidlowyProdukt, sprawdz_ean
from vexlab.przypadki_uzycia.allegro import BladAllegro, CzasMonotoniczny, SesjaAllegro
from vexlab.przypadki_uzycia.duplikaty_allegro import APIDuplikatow
from vexlab.przypadki_uzycia.format_odczytu_szkicu import roznica_opisu, zgodny_format_opisu
from vexlab.przypadki_uzycia.paczki_ofert import OfertaPodglad
from vexlab.przypadki_uzycia.przelicznik_cen_allegro import (
    PrzelicznikCen,
    RegulaKursowa,
    sprawdz_przelicznik,
)
from vexlab.przypadki_uzycia.roznice_weryfikacji import WeryfikacjaProduktu, porownanie
from vexlab.przypadki_uzycia.ustawienia_sprzedazy_allegro import (
    SlownikiSprzedazy,
    UstawieniaSprzedazy,
    niepotwierdzone_pola,
    pola_sprzedazy,
    sprawdz_slowniki,
    sprawdz_ustawienia,
)
from vexlab.przypadki_uzycia.vat_allegro import (
    UstawieniaVAT,
    VATKategorii,
    pola_vat,
    potwierdz_vat,
    sprawdz_vat,
)
from vexlab.przypadki_uzycia.zdjecia_ofert import lokalne_zdjecie


def skrot(dane: object) -> str:
    return sha256(json.dumps(dane, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def adres_zdjecia(url: str) -> bool:
    try:
        u = urlsplit(url)
        return (
            u.scheme == "https"
            and bool(u.hostname)
            and "." in (u.hostname or "")
            and not u.username
            and not u.password
            and u.port in {None, 443}
            and not re.fullmatch(r"[0-9.]+", u.hostname or "")
            and not any(c.isspace() for c in url)
            and len(url) <= 4096
        )
    except ValueError:
        return False


USTAWIENIA_DO_SPRAWDZENIA = "Utworzono — sprawdź ustawienia"


@dataclass(frozen=True)
class ParametrSzkicu:
    id: str
    nazwa: str
    typ: str
    wymagany: bool
    slownik: tuple[tuple[str, str], ...] = ()
    produktowy: bool = False
    wymagany_produkt: bool = field(default=False, repr=False)


def domyslne_zrodlo(p: ParametrSzkicu) -> str:
    nazwa = unicodedata.normalize("NFKD", p.nazwa.casefold())
    nazwa = " ".join(
        re.findall(r"[a-z0-9]+", "".join(c for c in nazwa if not unicodedata.combining(c)))
    )
    if nazwa in {"ean", "gtin", "ean gtin", "kod ean"}:
        return "ean"
    if nazwa in {
        "sku",
        "kod sku",
        "kod producenta",
        "numer katalogowy czesci",
        "numer katalogowy producenta",
    }:
        return "sku"
    return ""


@dataclass(frozen=True)
class ProduktSzkicu:
    id: str
    nazwa: str
    kategoria: str
    parametry: tuple[ParametrSzkicu, ...] = ()


@dataclass(frozen=True)
class UstawieniaSzkicu:
    waluta: str
    ilosc: int
    produkt: str = ""
    cena: str = ""
    wartosci: tuple[tuple[str, str], ...] = ()
    nowy: bool = field(default=False, repr=False)
    kategoria: str = field(default="", repr=False)
    zrodla: tuple[tuple[str, str], ...] = field(default=(), repr=False)
    sprzedaz: UstawieniaSprzedazy | None = field(default=None, repr=False)
    gotowosc: bool = field(default=False, repr=False)
    vat: UstawieniaVAT | None = field(default=None, repr=False)
    przelicznik: PrzelicznikCen | None = field(default=None, repr=False)
    automatyczny: bool = field(default=False, repr=False)
    pomin_ean: bool = field(default=False, repr=False)


@dataclass(frozen=True)
class PlanNowegoSzkicu:
    oferta: OfertaPodglad
    ustawienia: UstawieniaSzkicu
    konto: str
    srodowisko: str
    czas: float
    produkt: ProduktSzkicu | None
    bledy: tuple[str, ...]


@dataclass(frozen=True)
class ProbaTworzenia:
    zrodlo: str
    tresc: str
    status: int = 0
    ident: str = ""
    operacja: str = ""


@dataclass(frozen=True)
class WynikTworzenia:
    sku: str
    stan: str
    komunikat: str
    ident: str = ""
    odczytany_szkic: bool = False
    publikacja: str = ""


class NiezgodneDaneSzkicu(BladAllegro):
    """Potwierdzono ID szkicu, ale nie zgodność jego treści; ponowienie zabronione."""

    def __init__(self, ident: str, pola: tuple[str, ...]) -> None:
        self.ident = ident
        super().__init__(
            "KONFLIKT",
            f"Szkic {ident} istnieje na koncie Allegro, ale odczytana oferta nie odpowiada "
            "wysłanym danym INACTIVE. Do porównania: "
            + ", ".join(pola)
            + ". Zachowano blokadę ponowienia. Otwórz ten szkic i porównaj dane; "
            "nie twórz kolejnej oferty.",
        )


class NiepotwierdzonyProduktSzkicu(NiezgodneDaneSzkicu):
    """Oferta jest odczytana po ID; potwierdzenie produktu to osobny wynik."""

    def __init__(self, ident: str, produkt: str, roznice: tuple[str, ...] = ()) -> None:
        self.ident = ident
        BladAllegro.__init__(
            self,
            "KONFLIKT",
            f"Szkic {ident} został utworzony i odczytany na koncie Allegro. "
            f"Nie potwierdzono zgodności produktu Katalogu Allegro {produkt} "
            "z wysłaną nazwą, kategorią i parametrami. "
            + ("\n" + "\n".join(roznice) + "\n" if roznice else "")
            + "Sprawdź dane w istniejącym szkicu lub ponów sprawdzanie wyniku. "
            "Nie wysyłaj tej oferty ponownie.",
        )


class RejestrTworzenia(Protocol):
    def odczytaj(self, klucz: str) -> ProbaTworzenia | None: ...
    def rozpocznij(self, klucz: str, proba: ProbaTworzenia) -> None: ...
    def zapisz(self, klucz: str, proba: ProbaTworzenia) -> None: ...
    def usun(self, klucz: str) -> None: ...


@dataclass(frozen=True)
class KategoriaSzkicu:
    id: str
    nazwa: str


class APINowychSzkicow(APIDuplikatow, Protocol):
    def czy_istnieje_oferta(self, s: SesjaAllegro, ident: str) -> bool: ...
    def operacja_w_toku(self, s: SesjaAllegro, ident: str, operacja: str) -> bool: ...

    def reguly_kursowe(
        self, s: SesjaAllegro, odswiez: bool = False
    ) -> tuple[RegulaKursowa, ...]: ...
    def przelicznik_potwierdzony(self, s: SesjaAllegro, ident: str, u: PrzelicznikCen) -> bool: ...
    def przypnij_przelicznik(
        self, s: SesjaAllegro, ident: str, u: PrzelicznikCen, komenda: str
    ) -> None: ...
    def wynik_przelicznika(self, s: SesjaAllegro, ident: str, komenda: str) -> str: ...

    def vat_kategorii(
        self, s: SesjaAllegro, kategoria: str, odswiez: bool = False
    ) -> VATKategorii: ...
    def vat_oferty(self, s: SesjaAllegro, ident: str, kategoria: str) -> UstawieniaVAT: ...
    def slowniki_sprzedazy(
        self, s: SesjaAllegro, odswiez: bool = False, czesciowe: bool = False
    ) -> SlownikiSprzedazy: ...
    def kategorie(self, s: SesjaAllegro, fraza: str) -> tuple[KategoriaSzkicu, ...]: ...
    def nowy_produkt(
        self, s: SesjaAllegro, kategoria: str, odswiez: bool = False
    ) -> ProduktSzkicu: ...
    def potwierdz_nowy(
        self,
        s: SesjaAllegro,
        ident: str,
        nazwa: str,
        kategoria: str,
        parametry: list[dict[str, object]],
    ) -> bool | WeryfikacjaProduktu: ...
    def znajdz_produkty(
        self, s: SesjaAllegro, fraza: str, gtin: bool = False
    ) -> tuple[ProduktSzkicu, ...]: ...
    def produkt_szkicu(self, s: SesjaAllegro, ident: str) -> ProduktSzkicu: ...
    def wyslij_zdjecie(self, s: SesjaAllegro, url: str) -> str: ...
    def utworz_szkic(self, s: SesjaAllegro, dane: dict[str, object]) -> ProbaTworzenia: ...
    def znajdz_szkic(self, s: SesjaAllegro, external: str) -> dict[str, object] | None: ...
    def odczytaj_szkic(self, s: SesjaAllegro, ident: str) -> dict[str, object]: ...
    def operacja_tworzenia(self, s: SesjaAllegro, ident: str, operacja: str) -> bool: ...


def odcisk_zdalny(d: dict[str, object], nowy: bool = False) -> str:
    """Normalizacja pól żądania: dodatkowe pola odpowiedzi nie wpływają na wynik."""
    try:
        product = d["productSet"]
        if not isinstance(product, list):
            raise ValueError("productSet")
        first = product[0]
        if not isinstance(first, dict) or not isinstance(first["product"], dict):
            raise ValueError("product")
        selling, stock = d["sellingMode"], d["stock"]
        if not isinstance(selling, dict) or not isinstance(selling["price"], dict):
            raise ValueError("price")
        if not isinstance(stock, dict):
            raise ValueError("stock")
        price = selling["price"]
        external, publication = d["external"], d["publication"]
        if not isinstance(external, dict) or not isinstance(publication, dict):
            raise ValueError("publication")
        return skrot(
            {
                "name": d["name"],
                "product": "NOWY" if nowy else first["product"]["id"],
                "external": external["id"],
                "status": publication["status"],
                "amount": str(Decimal(str(price["amount"])).normalize()),
                "currency": price["currency"],
                "available": stock["available"],
                "unit": stock.get("unit", "UNIT"),
                "images": d["images"],
                "description": d["description"],
            }
        )
    except (ValueError, KeyError, IndexError, TypeError, InvalidOperation):
        raise BladAllegro(
            "ODPOWIEDZ", "Niepełna odpowiedź szkicu; nie potwierdzono treści."
        ) from None


def mozna_poprawic_przed_utworzeniem(wynik: WynikTworzenia | None) -> bool:
    return wynik is None or (
        not wynik.ident
        and wynik.stan
        in {
            "Nie sprawdzono",
            "Gotowa do utworzenia",
            "Do poprawy",
            "Odrzucono",
            "Nie wysłano",
            "Wstrzymano",
            "Anulowano",
            "Pominięto",
        }
    )


class NoweSzkiceAllegro:
    def __init__(
        self, api: APINowychSzkicow, rejestr: RejestrTworzenia, czas: CzasMonotoniczny
    ) -> None:
        self.api, self.rejestr, self.czas = api, rejestr, czas

    def _sesja(self, s: SesjaAllegro) -> None:
        if self.czas.teraz() >= s.wygasa:
            raise BladAllegro("WYGASLA", "Sesja wygasła. Połącz konto ponownie.")

    def przygotuj(self, s: SesjaAllegro, o: OfertaPodglad, u: UstawieniaSzkicu) -> PlanNowegoSzkicu:
        self._sesja(s)
        bledy = list(o.problemy)
        if u.gotowosc and u.sprzedaz is None:
            bledy.append("Uzupełnij GPSR, dostawę i warunki sprzedaży.")
        if u.gotowosc and u.ilosc == 0:
            bledy.append("Do publikacji potrzebna jest ilość większa od zera.")
        if u.sprzedaz:
            bledy.extend(sprawdz_ustawienia(u.sprzedaz))
        if not o.sku.strip() or len(o.sku.strip()) > 100:
            bledy.append("Brak poprawnego SKU/sygnatury (do 100 znaków).")
        if not 12 <= len(o.tytul) <= 75 or len(o.tytul.split()) < 3:
            bledy.append("Tytuł: 12–75 znaków i co najmniej 3 słowa.")
        try:
            cena = Decimal((u.cena or o.cena).replace(",", "."))
            if (
                not cena.is_finite()
                or not 0 < cena <= Decimal("999999999")
                or cena != cena.quantize(Decimal("0.01"))
            ):
                raise ValueError("cena")
        except (ValueError, InvalidOperation):
            bledy.append("Uzupełnij dodatnią cenę brutto (do 2 miejsc po przecinku).")
        if not re.fullmatch(r"[A-Z]{3}", u.waluta):
            bledy.append("Wybierz walutę ceny brutto.")
        if type(u.ilosc) is not int or not 0 <= u.ilosc <= 10000000:
            bledy.append("Ilość musi być liczbą całkowitą 0–10 000 000.")
        urls = self._zdjecia(o)
        if (
            not o.zdjecia
            or len(urls) > 16
            or not all(adres_zdjecia(url) or lokalne_zdjecie(url) for url in urls)
        ):
            bledy.append("Wymagane 1–16 zdjęć z dysku lub HTTPS w galerii/opisie.")
        if not o.sekcje and not o.opis.strip():
            bledy.append("Brak opisu oferty.")
        produkt = None
        try:
            if u.nowy:
                if not re.fullmatch(r"[0-9]{1,100}", u.kategoria):
                    raise BladAllegro("KATEGORIA", "Wybierz kategorię nowego produktu ręcznie.")
                produkt = replace(self.api.nowy_produkt(s, u.kategoria), nazwa=o.tytul)
                sources = dict(u.zrodla)
                for req in produkt.parametry:
                    source = domyslne_zrodlo(req)
                    if source == "ean" and u.pomin_ean:
                        continue
                    if source and req.id not in dict(u.wartosci) and req.id not in sources:
                        sources[req.id] = source
                u = self._zrodla_oferty(o, replace(u, zrodla=tuple(sources.items())), bledy)
                self._parametry(produkt, u, True)
                self._parametry(produkt, u)
                return self._plan(s, o, u, produkt, bledy)
            ident = u.produkt
            if not ident:
                if u.pomin_ean:
                    raise BladAllegro(
                        "PRODUKT",
                        "Pominięto EAN. Wybierz produkt ręcznie albo Nowy produkt w Allegro.",
                    )
                if not re.fullmatch(r"(?:[0-9]{8}|[0-9]{13})", o.ean):
                    raise BladAllegro("PRODUKT", "Brak EAN: wybierz produkt z Katalogu Allegro.")
                try:
                    sprawdz_ean(o.ean)
                except NieprawidlowyProdukt:
                    raise BladAllegro(
                        "PRODUKT", "EAN ma niepoprawną cyfrę kontrolną. Wybierz produkt ręcznie."
                    ) from None
                candidates = self.api.znajdz_produkty(s, o.ean, True)
                if len(candidates) != 1:
                    raise BladAllegro(
                        "PRODUKT", "Brak jednoznacznego produktu Allegro. Wybierz go ręcznie."
                    )
                ident = candidates[0].id
            UUID(ident)
            produkt = self.api.produkt_szkicu(s, ident)
            self._parametry(produkt, u)
        except ValueError:
            bledy.append("Nieprawidłowy identyfikator produktu Allegro.")
        except BladAllegro as exc:
            if exc.kod in {"AUTORYZACJA", "UPRAWNIENIA", "WYGASLA", "LIMIT", "SIEC"}:
                raise
            bledy.append(str(exc))
        return self._plan(s, o, u, produkt, bledy)

    @staticmethod
    def _zrodla_oferty(o: OfertaPodglad, u: UstawieniaSzkicu, bledy: list[str]) -> UstawieniaSzkicu:
        wartosci = dict(u.wartosci)
        for ident, zrodlo in u.zrodla:
            if zrodlo == "ean" and u.pomin_ean:
                wartosci.pop(ident, None)
                continue
            if zrodlo not in {"sku", "ean"}:
                bledy.append("Nieprawidłowe źródło parametru produktu.")
                continue
            wartosci[ident] = o.sku if zrodlo == "sku" else o.ean
            if zrodlo == "ean" and o.ean:
                try:
                    sprawdz_ean(o.ean)
                except NieprawidlowyProdukt:
                    bledy.append(
                        "Nieprawidłowa cyfra kontrolna EAN wybranego jako źródło parametru."
                    )
        return replace(u, wartosci=tuple(wartosci.items()))

    def _plan(
        self,
        s: SesjaAllegro,
        o: OfertaPodglad,
        u: UstawieniaSzkicu,
        produkt: ProduktSzkicu | None,
        bledy: list[str],
    ) -> PlanNowegoSzkicu:
        if u.przelicznik:
            try:
                sprawdz_przelicznik(u.przelicznik, s, u.waluta, self.api.reguly_kursowe(s))
            except BladAllegro as exc:
                if exc.kod in {"AUTORYZACJA", "UPRAWNIENIA", "WYGASLA", "LIMIT", "SIEC"}:
                    raise
                bledy.append(str(exc))
        if u.vat:
            try:
                sprawdz_vat(
                    u.vat, self.api.vat_kategorii(s, produkt.kategoria) if produkt else None
                )
            except BladAllegro as exc:
                if exc.kod in {"AUTORYZACJA", "UPRAWNIENIA", "WYGASLA", "LIMIT", "SIEC"}:
                    raise
                bledy.append(str(exc))
        try:
            opis = self._opis(o, {url: url for url in self._zdjecia(o)})
            if len(json.dumps(opis, ensure_ascii=False).encode()) > 40000:
                bledy.append("Opis przekracza 40 000 bajtów.")
        except BladAllegro as exc:
            bledy.append(str(exc))
        return PlanNowegoSzkicu(
            o, u, s.konto.id, s.srodowisko.value, self.czas.teraz(), produkt, tuple(bledy)
        )

    @staticmethod
    def _parametry(
        p: ProduktSzkicu, u: UstawieniaSzkicu, produktowe: bool = False
    ) -> list[dict[str, object]]:
        wartosci = dict(u.wartosci)
        wynik: list[dict[str, object]] = []
        for req in p.parametry:
            czy_produktowy = req.produktowy or (u.nowy and req.wymagany_produkt)
            if czy_produktowy != produktowe:
                continue
            pominiety_ean = u.pomin_ean and (
                domyslne_zrodlo(req) == "ean" or dict(u.zrodla).get(req.id) == "ean"
            )
            value = "" if pominiety_ean else wartosci.get(req.id, "").strip()
            if not value:
                if req.wymagany or (produktowe and req.wymagany_produkt):
                    if pominiety_ean and domyslne_zrodlo(req) == "ean":
                        raise BladAllegro(
                            "PARAMETRY",
                            "Ta kategoria Allegro wymaga parametru "
                            + req.nazwa
                            + ". Nie można wysłać jej bez EAN. Wybierz właściwą kategorię "
                            "lub podaj prawidłowy kod.",
                        )
                    raise BladAllegro("PARAMETRY", "Uzupełnij parametr: " + req.nazwa)
                continue
            if req.typ == "dictionary":
                if value not in dict(req.slownik):
                    raise BladAllegro("PARAMETRY", "Wybierz wartość słownikową: " + req.nazwa)
                wynik.append({"id": req.id, "valuesIds": [value]})
            elif req.typ in {"integer", "float", "string"}:
                if req.typ != "string":
                    try:
                        n = Decimal(value)
                        if not n.is_finite() or (req.typ == "integer" and n != n.to_integral()):
                            raise ValueError("liczba")
                    except (ValueError, InvalidOperation):
                        raise BladAllegro(
                            "PARAMETRY", "Nieprawidłowa liczba: " + req.nazwa
                        ) from None
                wynik.append({"id": req.id, "values": [value]})
            else:
                raise BladAllegro("PARAMETRY", "Nieobsługiwany typ parametru: " + req.nazwa)
        return wynik

    @staticmethod
    def _zdjecia(o: OfertaPodglad) -> tuple[str, ...]:
        return tuple(
            dict.fromkeys(
                (*o.zdjecia, *(e.adres for sekcja in o.sekcje for e in sekcja if e.typ == "obraz"))
            )
        )

    @staticmethod
    def _opis(o: OfertaPodglad, urls: dict[str, str]) -> dict[str, object]:
        if not o.sekcje:
            return {"sections": [{"items": [{"type": "TEXT", "content": o.opis}]}]}
        sekcje = []
        for sekcja in o.sekcje:
            if not 1 <= len(sekcja) <= 2:
                raise BladAllegro("OPIS", "Sekcja opisu musi zawierać 1–2 elementy.")
            items = []
            for e in sekcja:
                if e.typ == "tekst":
                    items.append({"type": "TEXT", "content": e.tekst})
                elif e.typ == "obraz" and e.adres in urls:
                    items.append({"type": "IMAGE", "url": urls[e.adres]})
                else:
                    raise BladAllegro("OPIS", "Niepoprawny element opisu.")
            sekcje.append({"items": items})
        return {"sections": sekcje}

    @staticmethod
    def klucz(s: SesjaAllegro, sku: str) -> str:
        return skrot([s.srodowisko.value, s.konto.id, sku.strip().casefold()])

    def _kontekst(self, s: SesjaAllegro, p: PlanNowegoSzkicu) -> None:
        self._sesja(s)
        if (p.konto, p.srodowisko) != (s.konto.id, s.srodowisko.value):
            raise BladAllegro("KONTO", "Plan dotyczy innego konta lub środowiska.")
        if p.bledy or p.produkt is None:
            raise BladAllegro("PLAN", "Najpierw popraw i sprawdź tę pozycję.")

    def _zrodlo(self, p: PlanNowegoSzkicu) -> str:
        dane = [repr(p.oferta), repr(p.ustawienia), repr(p.produkt)]
        if p.ustawienia.nowy:
            dane.extend(
                [
                    "NOWY",
                    p.ustawienia.kategoria,
                    repr(tuple((r.id, r.wymagany_produkt) for r in p.produkt.parametry))
                    if p.produkt
                    else "",
                ]
            )
        if p.ustawienia.pomin_ean:
            dane.append("POMIN_EAN_ALLEGRO")
        if p.ustawienia.sprzedaz is not None or p.ustawienia.gotowosc:
            dane.extend([repr(p.ustawienia.sprzedaz), str(p.ustawienia.gotowosc)])
        if p.ustawienia.vat is not None:
            dane.append(repr(p.ustawienia.vat))
        if p.ustawienia.przelicznik is not None:
            dane.append(repr(p.ustawienia.przelicznik))
        return skrot(dane)

    def utworz(
        self, s: SesjaAllegro, p: PlanNowegoSzkicu, anulowano: Callable[[], bool]
    ) -> WynikTworzenia:
        self._kontekst(s, p)
        o, u = p.oferta, p.ustawienia
        if s.aplikacja is None or not s.aplikacja.zapis_szkicow:
            raise BladAllegro(
                "UPRAWNIENIA", "Zmień uprawnienia konta: wymagana zgoda na zapis szkiców."
            )
        k = self.klucz(s, o.sku)
        if self.rejestr.odczytaj(k) is not None:
            return self.sprawdz(s, p)
        if anulowano():
            return WynikTworzenia(o.sku, "Anulowano", "Nie wysłano żądania tworzenia.")
        if p.produkt is None:
            raise BladAllegro("PLAN", "Brak wybranego produktu.")
        if u.nowy:
            self.api.nowy_produkt(s, u.kategoria, True)
        swiezy = self.przygotuj(s, o, replace(u, produkt=p.produkt.id))
        if swiezy.bledy or swiezy.produkt != p.produkt:
            raise BladAllegro(
                "PLAN",
                "Dane lub wymagania produktu zmieniły się. Sprawdź plan ponownie. "
                + "; ".join(swiezy.bledy),
            )
        if u.sprzedaz:
            sprawdz_slowniki(u.sprzedaz, self.api.slowniki_sprzedazy(s, czesciowe=True))
        urls = {}
        for url in self._zdjecia(o):
            self._sesja(s)
            if anulowano():
                return WynikTworzenia(
                    o.sku, "Anulowano", "Nie utworzono szkicu; część zdjęć mogła zostać przesłana."
                )
            urls[url] = self.api.wyslij_zdjecie(s, url)
        if p.produkt is None:
            raise BladAllegro("PLAN", "Brak wybranego produktu Allegro.")
        dane: dict[str, object] = {
            "name": o.tytul,
            "productSet": [{"product": {"id": p.produkt.id, "images": []}}],
            "category": {"id": p.produkt.kategoria},
            "parameters": self._parametry(p.produkt, u),
            "stock": {"available": u.ilosc, "unit": "UNIT"},
            "sellingMode": {
                "format": "BUY_NOW",
                "price": {
                    "amount": str(Decimal((u.cena or o.cena).replace(",", "."))),
                    "currency": u.waluta,
                },
            },
            "images": list(dict.fromkeys(urls[url] for url in o.zdjecia)),
            "description": self._opis(o, urls),
            "external": {"id": o.sku.strip()},
            "publication": {"status": "INACTIVE", "republish": False},
        }
        if u.nowy:
            dane["productSet"] = [
                {
                    "product": {
                        "name": o.tytul,
                        "category": {"id": p.produkt.kategoria},
                        "parameters": self._parametry(p.produkt, u, True),
                        "images": list(dict.fromkeys(urls[url] for url in o.zdjecia)),
                    }
                }
            ]
        if u.sprzedaz:
            fields, gpsr = pola_sprzedazy(u.sprzedaz)
            dane.update(fields)
            zestaw = dane["productSet"]
            if not isinstance(zestaw, list):
                raise BladAllegro("PLAN", "Niepoprawny zestaw produktu w szkicu.")
            zestaw[0].update(gpsr)
        if u.vat:
            dane["taxSettings"] = pola_vat(u.vat)
        proba = ProbaTworzenia(self._zrodlo(p), odcisk_zdalny(dane, u.nowy))
        if anulowano():
            return WynikTworzenia(o.sku, "Anulowano", "Nie wysłano żądania tworzenia.")
        self._sesja(s)
        self.rejestr.rozpocznij(k, proba)
        # Od tej chwili awaria nie może pozwolić na ponowienie POST.
        try:
            if (
                self.api.znajdz_szkic(s, o.sku.strip()) is not None
                or self.api.znajdz_szkic(s, "vexlab-" + k) is not None
            ):
                return WynikTworzenia(
                    o.sku,
                    "Wymaga sprawdzenia",
                    "Istnieje oferta o tym kluczu. Nie utworzono kolejnej.",
                )
            self._sesja(s)
            if anulowano():
                self.rejestr.usun(k)
                return WynikTworzenia(o.sku, "Anulowano", "Nie wysłano żądania tworzenia.")
        except BladAllegro:
            self.rejestr.usun(k)  # Nie wysłano POST.
            raise
        try:
            przyjecie = self.api.utworz_szkic(s, dane)
        except BladAllegro as exc:
            if exc.kod == "ODRZUCONO":
                self.rejestr.usun(k)
            raise
        self.rejestr.zapisz(
            k,
            ProbaTworzenia(
                proba.zrodlo, proba.tresc, przyjecie.status, przyjecie.ident, przyjecie.operacja
            ),
        )
        if przyjecie.status == 202:
            return WynikTworzenia(
                o.sku,
                "Przetwarzanie",
                "Allegro przyjęło zlecenie. Sprawdź wynik później.",
                przyjecie.ident,
            )
        return self.sprawdz(s, p)

    def dokoncz_przelicznik(
        self,
        s: SesjaAllegro,
        p: PlanNowegoSzkicu,
        anulowano: Callable[[], bool],
    ) -> WynikTworzenia:
        """Osobny zapis po potwierdzeniu oferty; istniejąca próba oznacza tylko GET."""
        wynik = self.sprawdz(s, p)
        u = p.ustawienia.przelicznik
        if (
            u is None
            or not wynik.ident
            or wynik.stan
            not in {
                "Utworzono szkic",
                "Szkic kompletny",
                "Szkic do poprawy",
                USTAWIENIA_DO_SPRAWDZENIA,
            }
            or anulowano()
        ):
            return wynik
        try:
            sprawdz_przelicznik(u, s, p.ustawienia.waluta)
            if s.aplikacja is None or not s.aplikacja.zapis_szkicow:
                raise BladAllegro("UPRAWNIENIA", "Włącz zgodę konta na zapis ofert Allegro.")
            if self.api.przelicznik_potwierdzony(s, wynik.ident, u):
                return replace(wynik, komunikat=wynik.komunikat + " Przelicznik cen potwierdzony.")
            key = skrot(["PRZELICZNIK-CEN-V1", s.srodowisko.value, s.konto.id, wynik.ident])
            proba = self.rejestr.odczytaj(key)
            if proba is None:
                sprawdz_przelicznik(u, s, p.ustawienia.waluta, self.api.reguly_kursowe(s))
                dane = self.api.odczytaj_szkic(s, wynik.ident)
                pub = dane.get("publication")
                markets = pub.get("marketplaces") if isinstance(pub, dict) else None
                base = markets.get("base") if isinstance(markets, dict) else None
                if not isinstance(base, dict) or base.get("id") != "allegro-pl":
                    raise BladAllegro(
                        "PRZELICZNIK",
                        "Nie potwierdzono allegro.pl jako rynku bazowego. Nie przypięto reguły.",
                    )
                if anulowano():
                    return wynik
                self._sesja(s)
                proba = ProbaTworzenia(skrot(repr(u)), skrot(repr(u)), 0, wynik.ident, str(uuid4()))
                self.rejestr.rozpocznij(key, proba)
                self.api.przypnij_przelicznik(s, wynik.ident, u, proba.operacja)
            elif proba.zrodlo != skrot(repr(u)) or proba.ident != wynik.ident:
                raise BladAllegro(
                    "PRZELICZNIK",
                    "Zapisano inną konfigurację przelicznika. Sprawdź istniejącą ofertę w Allegro.",
                )
            if self.api.przelicznik_potwierdzony(s, wynik.ident, u):
                wynik = self.sprawdz(s, p)
                return replace(wynik, komunikat=wynik.komunikat + " Przelicznik cen potwierdzony.")
            opis = self.api.wynik_przelicznika(s, wynik.ident, proba.operacja)
        except BladAllegro as exc:
            opis = str(exc)
        return replace(
            wynik,
            stan=(
                "Szkic do poprawy"
                if wynik.stan == "Szkic do poprawy"
                else USTAWIENIA_DO_SPRAWDZENIA
            ),
            komunikat=wynik.komunikat + " Przelicznik cen: " + opis,
        )

    def _zgodny_format_odczytu(
        self, d: dict[str, object], p: PlanNowegoSzkicu, proba: ProbaTworzenia
    ) -> bool:
        # Kandydat musi odtworzyć dokładny historyczny odcisk. Nie zastępujemy
        # treści odczytu danymi planu bez osobnej kontroli ich zgodności.
        images = d.get("images")
        if not isinstance(images, list):
            return False
        urls: list[str] = []
        for item in images:
            url = item.get("url") if isinstance(item, dict) else item
            if not isinstance(url, str):
                return False
            urls.append(url)
        source = tuple(dict.fromkeys(p.oferta.zdjecia))
        if len(urls) != len(source):
            return False
        mapping = dict(zip(source, urls, strict=True))
        if any(url not in mapping for url in self._zdjecia(p.oferta)):
            return False
        expected = self._opis(p.oferta, mapping)
        if not zgodny_format_opisu(d.get("description"), expected):
            return False
        candidate = dict(d)
        candidate["images"], candidate["description"] = urls, expected
        return odcisk_zdalny(candidate, p.ustawienia.nowy) == proba.tresc

    @staticmethod
    def _potwierdzony_szkic(
        d: dict[str, object], p: PlanNowegoSzkicu, proba: ProbaTworzenia
    ) -> bool:
        publication, external = d.get("publication"), d.get("external")
        return (
            bool(proba.ident)
            and proba.ident == d.get("id")
            and proba.status in {201, 202}
            and (proba.status != 202 or bool(proba.operacja))
            and isinstance(publication, dict)
            and publication.get("status") == "INACTIVE"
            and isinstance(external, dict)
            and external.get("id") == p.oferta.sku.strip()
        )

    def _roznice_tresci(self, d: dict[str, object], p: PlanNowegoSzkicu) -> tuple[str, ...]:
        selling = d.get("sellingMode")
        price = selling.get("price") if isinstance(selling, dict) else None
        stock = d.get("stock")
        pola = []
        if d.get("name") != p.oferta.tytul:
            pola.append(porownanie("Tytuł", p.oferta.tytul, d.get("name")))
        if isinstance(price, dict):
            try:
                if Decimal(str(price.get("amount"))) != Decimal(
                    (p.ustawienia.cena or p.oferta.cena).replace(",", ".")
                ):
                    pola.append(
                        porownanie("Cena", p.ustawienia.cena or p.oferta.cena, price.get("amount"))
                    )
            except InvalidOperation:
                pola.append("format ceny")
            if price.get("currency") != p.ustawienia.waluta:
                pola.append(porownanie("Waluta", p.ustawienia.waluta, price.get("currency")))
        if isinstance(stock, dict):
            if skrot(stock.get("available")) != skrot(p.ustawienia.ilosc):
                pola.append(
                    porownanie("Ilość lub jej format", p.ustawienia.ilosc, stock.get("available"))
                )
            if stock.get("unit", "UNIT") != "UNIT":
                pola.append(porownanie("Jednostka stanu", "UNIT", stock.get("unit")))
        if not isinstance(price, dict):
            pola.append("brak ceny w odczycie")
        if not isinstance(stock, dict):
            pola.append("brak ilości w odczycie")
        images = d.get("images")
        urls = (
            [item.get("url") if isinstance(item, dict) else item for item in images]
            if isinstance(images, list)
            else []
        )
        source = tuple(dict.fromkeys(p.oferta.zdjecia))
        if len(urls) != len(source):
            pola.append(f"liczba zdjęć (wysłano {len(source)}, odczytano {len(urls)})")
        elif not all(isinstance(url, str) for url in urls):
            pola.append("format adresów zdjęć")
        else:
            mapping = dict(zip(source, cast(list[str], urls), strict=True))
            if any(url not in mapping for url in self._zdjecia(p.oferta)):
                pola.append("zdjęcia użyte w opisie")
            elif not zgodny_format_opisu(d.get("description"), self._opis(p.oferta, mapping)):
                pola.append(
                    "Opis: " + roznica_opisu(d.get("description"), self._opis(p.oferta, mapping))
                )
        return tuple(pola) or ("adresy lub kolejność zdjęć albo techniczna reprezentacja treści",)

    def sprawdz(self, s: SesjaAllegro, p: PlanNowegoSzkicu) -> WynikTworzenia:
        self._kontekst(s, p)
        k = self.klucz(s, p.oferta.sku)
        proba = self.rejestr.odczytaj(k)
        if proba is None:
            return WynikTworzenia(
                p.oferta.sku,
                "Nie wysłano",
                "Nie zarejestrowano próby wysłania tej oferty. "
                "Sprawdzenie wyników tylko odczytuje stan — nie wysyła nowych ofert.",
            )
        if proba.zrodlo != self._zrodlo(p):
            raise BladAllegro(
                "KONFLIKT",
                "Dla tego SKU zapisano inną wersję danych. Nie utworzono kolejnej oferty. "
                "Wybierz Więcej działań → Sprawdź blokadę i ponów. "
                "Program najpierw sprawdzi poprzednie ID oraz konto Allegro.",
            )
        if proba.operacja and not self.api.operacja_tworzenia(s, proba.ident, proba.operacja):
            return WynikTworzenia(
                p.oferta.sku,
                "Przetwarzanie",
                "Sprawdź wynik później; nie ponawiaj tworzenia.",
                proba.ident,
            )
        d = (
            self.api.odczytaj_szkic(s, proba.ident)
            if proba.ident
            else (
                self.api.znajdz_szkic(s, p.oferta.sku.strip())
                or self.api.znajdz_szkic(s, "vexlab-" + k)
            )
        )
        if d is None:
            return WynikTworzenia(
                p.oferta.sku,
                "Wynik nieznany",
                "Nie znaleziono szkicu. Ponowienie pozostaje zablokowane.",
            )
        if p.produkt is None:
            raise BladAllegro("PLAN", "Brak wybranego produktu.")
        ident = d.get("id")
        if not isinstance(ident, str) or not ident.isascii() or not ident.isdigit():
            raise BladAllegro("ODPOWIEDZ", "Brak prawidłowego ID utworzonego szkicu.")
        if proba.ident and ident != proba.ident:
            raise BladAllegro("KONFLIKT", "Odczytano inne ID oferty. Zachowano blokadę ponowienia.")
        publication, external = d.get("publication"), d.get("external")
        if isinstance(publication, dict) and publication.get("status") == "ACTIVE":
            if (
                not proba.ident
                or not isinstance(external, dict)
                or external.get("id") != p.oferta.sku.strip()
            ):
                raise BladAllegro(
                    "KONFLIKT", "Nie potwierdzono tożsamości opublikowanej oferty. Nie ponawiaj."
                )
            return WynikTworzenia(
                p.oferta.sku,
                "Opublikowane",
                "Allegro potwierdziło ACTIVE dla zapisanego ID oferty i SKU. "
                "Oferta jest opublikowana; nie zostanie utworzona ponownie.",
                ident,
            )
        parametry = d.get("parameters", [])
        if not isinstance(parametry, list):
            raise BladAllegro("ODPOWIEDZ", "Brak prawidłowych parametrów odczytanej oferty.")
        for oczekiwany in self._parametry(p.produkt, p.ustawienia):
            actual = next(
                (v for v in parametry if isinstance(v, dict) and v.get("id") == oczekiwany["id"]),
                None,
            )
            field = "valuesIds" if "valuesIds" in oczekiwany else "values"
            if actual is None or actual.get(field) != oczekiwany[field]:
                raise BladAllegro(
                    "KONFLIKT", "Odczytane parametry różnią się od planu. Zachowano blokadę."
                )
        if d.get("category") != {"id": p.produkt.kategoria}:
            kategoria = d.get("category")
            if not isinstance(kategoria, dict) or kategoria.get("id") != p.produkt.kategoria:
                raise BladAllegro("KONFLIKT", "Odczytana kategoria różni się od planu.")
        if p.ustawienia.nowy:
            zestaw = d.get("productSet")
            first = zestaw[0] if isinstance(zestaw, list) and zestaw else None
            prod = first.get("product") if isinstance(first, dict) else None
            ident_prod = prod.get("id") if isinstance(prod, dict) else None
            publikacja = prod.get("publication") if isinstance(prod, dict) else None
            if isinstance(publikacja, dict) and publikacja.get("status") in {
                "NOT_LISTED",
                "REMOVED",
            }:
                raise BladAllegro(
                    "KONFLIKT", "Produkt nie został przyjęty do katalogu. Nie ponawiaj."
                )
            kontrola = (
                self.api.potwierdz_nowy(
                    s,
                    ident_prod,
                    p.oferta.tytul,
                    p.produkt.kategoria,
                    self._parametry(p.produkt, p.ustawienia, True),
                )
                if isinstance(ident_prod, str)
                else WeryfikacjaProduktu(("Brak prawidłowego ID produktu w odczytanym szkicu.",))
            )
            if not kontrola:
                if self._potwierdzony_szkic(d, p, proba):
                    raise NiepotwierdzonyProduktSzkicu(
                        ident,
                        ident_prod if isinstance(ident_prod, str) else "(brak ID)",
                        kontrola.roznice if isinstance(kontrola, WeryfikacjaProduktu) else (),
                    )
                raise BladAllegro(
                    "KONFLIKT",
                    "Nie potwierdzono nowego produktu Katalogu Allegro. "
                    "Sprawdź wynik; nie ponawiaj.",
                )
        if odcisk_zdalny(d, p.ustawienia.nowy) != proba.tresc and not self._zgodny_format_odczytu(
            d, p, proba
        ):
            if self._potwierdzony_szkic(d, p, proba):
                raise NiezgodneDaneSzkicu(ident, self._roznice_tresci(d, p))
            raise BladAllegro(
                "KONFLIKT",
                "Odczytana oferta nie odpowiada wysłanym danym INACTIVE. Zachowano blokadę.",
            )
        # Brak metadanych akceptacji po awarii nadal nie dowodzi zakończenia operacji.
        if proba.status not in {201, 202} or (proba.status == 202 and not proba.operacja):
            return WynikTworzenia(
                p.oferta.sku,
                "Wymaga sprawdzenia",
                "Znaleziono zgodny szkic, ale nie potwierdzono zakończenia zlecenia.",
                ident,
            )
        brak_potwierdzenia = (
            list(niepotwierdzone_pola(d, p.ustawienia.sprzedaz)) if p.ustawienia.sprzedaz else []
        )
        if p.ustawienia.vat and not potwierdz_vat(d, p.ustawienia.vat):
            brak_potwierdzenia.append("stawki VAT")
        if p.ustawienia.przelicznik:
            try:
                if not self.api.przelicznik_potwierdzony(s, ident, p.ustawienia.przelicznik):
                    brak_potwierdzenia.append(
                        "przelicznik cen — otwórz Przelicznik cen → Dokończ przypinanie"
                    )
            except BladAllegro as exc:
                brak_potwierdzenia.append("przelicznik cen: " + str(exc))
        uwagi = []
        validation = d.get("validation")
        groups = [d.get("warnings")]
        if isinstance(validation, dict):
            groups.extend((validation.get("warnings"), validation.get("errors")))
        for group in groups:
            if isinstance(group, list):
                for error in group[:10]:
                    if isinstance(error, dict):
                        uwagi.append(
                            str(
                                error.get("userMessage")
                                or error.get("message")
                                or error.get("code")
                                or "Uwaga walidacji"
                            )[:300]
                        )
        ma_bledy = isinstance(validation, dict) and bool(validation.get("errors"))
        komplet = p.ustawienia.sprzedaz is not None
        stan = (
            "Szkic do poprawy"
            if ma_bledy
            else USTAWIENIA_DO_SPRAWDZENIA
            if brak_potwierdzenia
            else (
                "Szkic kompletny"
                if komplet
                and isinstance(validation, dict)
                and validation.get("errors") == []
                and bool(validation.get("validatedAt"))
                else "Utworzono szkic"
            )
        )
        return WynikTworzenia(
            p.oferta.sku,
            stan,
            (
                "Zapisano komplet ustawień; Allegro nie zgłasza błędów walidacji. "
                "Publikacja osobno."
                if stan == "Szkic kompletny"
                else (
                    "Oferta została utworzona w Allegro. Nie potwierdzono zgodności odczytu: "
                    + ", ".join(brak_potwierdzenia)
                    + ". Sprawdź te pola w istniejącej ofercie "
                    "lub kliknij „Sprawdź wyniki wysyłki”. "
                    "Nie twórz oferty ponownie. "
                )
                if brak_potwierdzenia
                else "Potwierdzono INACTIVE. Sprawdź uwagi Allegro przed publikacją. "
            )
            + "; ".join(uwagi),
            ident,
        )
