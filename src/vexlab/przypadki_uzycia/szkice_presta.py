"""Niezależne oferty sklepu: wyłącznie tworzenie nieaktywnych produktów."""

import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import asdict, dataclass, field, replace
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Protocol

from vexlab.przypadki_uzycia.media import ZdjecieDane
from vexlab.przypadki_uzycia.podglad_zdjec import ZrodloObrazu
from vexlab.przypadki_uzycia.prestashop import (
    BladPresta,
    KonfiguracjaPresta,
    OdpowiedzPresta,
    PozycjaPresta,
)


@dataclass(frozen=True)
class OfertaPresta:
    sku: str
    tytul: str
    opis: str = field(repr=False)
    skrot: str = field(default="", repr=False)
    ean: str = ""
    netto: str = ""
    waluta: str = ""
    ilosc: int = 0
    kategoria: str = ""
    producent: str = "0"
    podatek: str = "0"
    zdjecia: tuple[str, ...] = field(default=(), repr=False)

    def sprawdz(self) -> None:
        if not re.fullmatch(r"[A-Za-z0-9._ /-]{1,32}", self.sku) or not self.sku.strip():
            raise BladPresta(
                "DANE", "PrestaShop: SKU/reference musi mieć 1–32 znaków bez znaków filtrów."
            )
        if not 1 <= len(self.tytul.strip()) <= 128 or any(c in self.tytul for c in "<>{}="):
            raise BladPresta("DANE", "PrestaShop: tytuł musi mieć 1–128 znaków, bez < > { } =.")
        if self.ean and not re.fullmatch(r"[0-9]{13}", self.ean):
            raise BladPresta("DANE", "PrestaShop: EAN musi być pusty albo mieć 13 cyfr.")
        if not re.fullmatch(r"[A-Z]{3}", self.waluta):
            raise BladPresta("DANE", "PrestaShop: najpierw odczytaj walutę bazową sklepu.")
        try:
            cena = Decimal(self.netto.replace(",", "."))
            if (
                not cena.is_finite()
                or not 0 < cena <= Decimal("999999999")
                or cena != cena.quantize(Decimal("0.000001"))
            ):
                raise ValueError()
        except (InvalidOperation, ValueError):
            raise BladPresta(
                "DANE", "PrestaShop: wpisz dodatnią cenę netto, maksymalnie 6 miejsc po przecinku."
            ) from None
        if type(self.ilosc) is not int or not 0 <= self.ilosc <= 1_000_000:
            raise BladPresta("DANE", "PrestaShop: ilość musi być od 0 do 1 000 000.")
        if not re.fullmatch(r"[1-9][0-9]{0,9}", self.kategoria):
            raise BladPresta("DANE", "PrestaShop: wybierz kategorię sklepu.")
        if any(not re.fullmatch(r"0|[1-9][0-9]{0,9}", v) for v in (self.producent, self.podatek)):
            raise BladPresta("DANE", "PrestaShop: nieprawidłowy producent lub reguła podatku.")
        if len(self.opis) > 1_000_000 or len(self.skrot) > 800:
            raise BladPresta("DANE", "PrestaShop: opis do 1 MB, krótki opis do 800 znaków.")
        if len(self.zdjecia) > 16 or len(set(self.zdjecia)) != len(self.zdjecia):
            raise BladPresta("DANE", "PrestaShop: maksymalnie 16 różnych zdjęć.")
        if any(
            not (u.startswith("https://") or re.fullmatch(r"vexlab-image:[0-9a-f]{64}", u))
            or len(u) > 4096
            for u in self.zdjecia
        ):
            raise BladPresta(
                "DANE", "PrestaShop: zdjęcia muszą pochodzić z HTTPS lub galerii VexLab."
            )

    @property
    def odcisk(self) -> str:
        return hashlib.sha256(
            json.dumps(asdict(self), ensure_ascii=False, sort_keys=True).encode()
        ).hexdigest()


@dataclass(frozen=True)
class WynikPresta:
    sku: str
    stan: str
    powod: str
    ident: str = ""


@dataclass(frozen=True)
class ZapisPresta:
    odcisk: str
    ident: str = ""
    etapy: tuple[str, ...] = ()
    pending: str = "produkt"
    obrazy: tuple[tuple[int, str], ...] = ()


@dataclass(frozen=True)
class SlownikiOfertPresta:
    producenci: tuple[PozycjaPresta, ...]
    podatki: tuple[PozycjaPresta, ...]
    waluta: str = ""
    jezyk_domyslny: str = ""


class DziennikPresta(Protocol):
    def odczytaj(self, klucz: str) -> ZapisPresta | None: ...
    def rezerwuj(self, klucz: str, zapis: ZapisPresta) -> bool: ...
    def porownaj_i_zapisz(self, klucz: str, stary: ZapisPresta, nowy: ZapisPresta) -> bool: ...


class TransportZapisuPresta(Protocol):
    def zadanie(
        self,
        k: KonfiguracjaPresta,
        metoda: str,
        zasob: str,
        parametry: dict[str, str],
        dane: bytes = b"",
        typ: str = "application/xml",
    ) -> OdpowiedzPresta: ...


class APISzkicowPresta(Protocol):
    def metadane(self, k: KonfiguracjaPresta) -> tuple[str, str]: ...
    def slowniki(self, k: KonfiguracjaPresta) -> SlownikiOfertPresta: ...
    def znajdz(self, k: KonfiguracjaPresta, sku: str) -> tuple[str, ...]: ...
    def utworz(self, k: KonfiguracjaPresta, oferta: OfertaPresta) -> str: ...
    def potwierdz(
        self, k: KonfiguracjaPresta, ident: str, oferta: OfertaPresta, obrazy: tuple[str, ...] = ()
    ) -> bool: ...
    def ilosc(self, k: KonfiguracjaPresta, ident: str, ilosc: int, tylko_sprawdz: bool) -> bool: ...
    def zdjecie(self, k: KonfiguracjaPresta, ident: str, obraz: bytes) -> str: ...


def cena_netto_presta(zrodlo: str, brutto: bool, vat: str) -> str:
    """Jawna konwersja paczki, bez mieszania walut lub reguł podatku sklepu."""
    try:
        net = Decimal(zrodlo.replace(" ", "").replace(",", "."))
        stawka = Decimal(vat)
        if not net.is_finite() or not stawka.is_finite() or not 0 <= stawka <= 100:
            raise ValueError()
        if brutto:
            net /= 1 + stawka / 100
        net = net.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
        if not 0 < net <= Decimal("999999999"):
            raise ValueError()
        return format(net, "f")
    except (InvalidOperation, ValueError):
        raise BladPresta("DANE", "Nieprawidłowa cena źródłowa lub VAT przeliczenia.") from None


class WyslijProduktyPresta:
    def __init__(self, api: APISzkicowPresta, dziennik: DziennikPresta, obrazy: ZrodloObrazu):
        self.api, self.dziennik, self.obrazy = api, dziennik, obrazy

    @staticmethod
    def klucz(k: KonfiguracjaPresta, sku: str) -> str:
        return hashlib.sha256(f"{k.adres}|{k.sklep}|{sku.casefold()}".encode()).hexdigest()

    def _zmien(self, key: str, old: ZapisPresta, new: ZapisPresta) -> ZapisPresta:
        if not self.dziennik.porownaj_i_zapisz(key, old, new):
            raise BladPresta(
                "ROWNOCZESNIE",
                "Inny proces zmienił próbę PrestaShop. Sprawdź wynik; nie "
                "wykonano kolejnego zapisu.",
            )
        return new

    def wynik_bledu(self, k: KonfiguracjaPresta, o: OfertaPresta, powod: str) -> WynikPresta:
        try:
            z = self.dziennik.odczytaj(self.klucz(k, o.sku))
        except BladPresta:
            z = None
        state = "Nie wysłano" if z and z.pending == "gotowy" else "Sprawdź wynik"
        return WynikPresta(o.sku, state, powod, z.ident if z else "")

    def sprawdz_sklep(self, k: KonfiguracjaPresta) -> str:
        waluta, jezyk = self.api.metadane(k)
        if jezyk != k.jezyk:
            raise BladPresta(
                "JEZYK",
                "Tworzenie wymaga domyślnego języka sklepu. Wybierz go w Integracjach PrestaShop.",
            )
        return waluta

    def wykonaj(
        self,
        k: KonfiguracjaPresta,
        oferta: OfertaPresta,
        stop: Callable[[], bool],
        *,
        sprawdzenie: bool = False,
        waluta_sklepu: str | None = None,
    ) -> WynikPresta:
        k = k.sprawdz()
        if not k.sklep or not k.jezyk:
            raise BladPresta("WYBOR", "Wybierz sklep i język PrestaShop.")
        oferta.sprawdz()
        aktualna_waluta = waluta_sklepu if waluta_sklepu is not None else self.sprawdz_sklep(k)
        if aktualna_waluta != oferta.waluta:
            raise BladPresta(
                "WALUTA",
                "Waluta oferty różni się od bazowej waluty sklepu. Popraw cenę "
                "netto; nie przeliczamy walut automatycznie.",
            )
        key = self.klucz(k, oferta.sku)
        z = self.dziennik.odczytaj(key)
        if stop():
            return WynikPresta(oferta.sku, "Wstrzymano", "Nie rozpoczęto nowego żądania.")
        if z and z.odcisk != oferta.odcisk and z.pending != "gotowy":
            return WynikPresta(
                oferta.sku,
                "Sprawdź wynik",
                "Istnieje zapis z innymi ustawieniami. Nie powtarzamy tworzenia.",
                z.ident,
            )
        ids = self.api.znajdz(k, oferta.sku)
        if (not z or z.pending == "gotowy") and ids:
            return WynikPresta(
                oferta.sku,
                "Już w sklepie",
                "SKU już istnieje. Nie zmieniono produktu.",
                ids[0] if len(ids) == 1 else "",
            )
        if z and not z.ident and z.pending != "gotowy":
            return WynikPresta(
                oferta.sku,
                "Sprawdź wynik",
                "Niepewny wynik tworzenia. Nie ponowiono POST. Produkt znaleziony po SKU "
                "wymaga ręcznej oceny w sklepie; brak dowodu własności tej próby.",
                ids[0] if len(ids) == 1 else "",
            )
        images: tuple[ZdjecieDane, ...] = ()
        if not z or z.pending == "gotowy":
            if sprawdzenie:
                return WynikPresta(oferta.sku, "Nie wysłano", "Brak rozpoczętej próby tworzenia.")
            przygotowane = []
            for url in oferta.zdjecia:
                if stop():
                    return WynikPresta(
                        oferta.sku, "Wstrzymano", "Zatrzymano przed utworzeniem produktu."
                    )
                obraz = self.obrazy.pobierz_obraz(url)
                if not obraz.dane.startswith(b"\xff\xd8") or len(obraz.dane) > 8 * 1024 * 1024:
                    raise BladPresta("DANE", "Zdjęcie musi być przygotowanym JPEG do 8 MiB.")
                przygotowane.append(obraz)
            images = tuple(przygotowane)
            if not z:
                z = ZapisPresta(oferta.odcisk, pending="gotowy")
                if not self.dziennik.rezerwuj(key, z):
                    return WynikPresta(
                        oferta.sku,
                        "Sprawdź wynik",
                        "Równoległa próba tworzenia; nie wysłano kolejnego POST.",
                    )
            if stop():
                return WynikPresta(
                    oferta.sku, "Wstrzymano", "Zatrzymano przed POST. Można jawnie wznowić wysyłkę."
                )
            z = self._zmien(key, z, ZapisPresta(oferta.odcisk, pending="produkt"))
            try:
                ident = self.api.utworz(k, oferta)
            except BladPresta as exc:
                if exc.kod == "UPRAWNIENIA":
                    self._zmien(key, z, ZapisPresta(oferta.odcisk, pending="gotowy"))
                raise
            z = self._zmien(key, z, ZapisPresta(z.odcisk, ident, (), ""))
        if not self.api.potwierdz(k, z.ident, oferta):
            return WynikPresta(
                oferta.sku,
                "Sprawdź wynik",
                "Nie potwierdzono nieaktywnego produktu i jego ustawień. Niczego nie nadpisano.",
                z.ident,
            )
        if z.pending.startswith("zdjecie"):
            return WynikPresta(
                oferta.sku,
                "Nieaktywne · sprawdź zdjęcia",
                "Niepewne przesłanie zdjęcia. Nie powtórzono POST; sprawdź galerię w sklepie.",
                z.ident,
            )
        etapy = list(z.etapy)
        if "ilosc" not in etapy:
            if stop():
                return WynikPresta(
                    oferta.sku,
                    "Nieaktywne · do uzupełnienia",
                    "Zatrzymano przed ustawieniem ilości.",
                    z.ident,
                )
            if z.pending == "ilosc" or sprawdzenie:
                if not self.api.ilosc(k, z.ident, oferta.ilosc, True):
                    return WynikPresta(
                        oferta.sku,
                        "Nieaktywne · sprawdź ilość",
                        "Nie potwierdzono ilości. Nie ponowiono zapisu.",
                        z.ident,
                    )
            else:
                z = self._zmien(key, z, replace(z, etapy=tuple(etapy), pending="ilosc"))
                if not self.api.ilosc(k, z.ident, oferta.ilosc, False):
                    return WynikPresta(
                        oferta.sku,
                        "Nieaktywne · sprawdź ilość",
                        "Nie potwierdzono ilości.",
                        z.ident,
                    )
            etapy.append("ilosc")
            z = self._zmien(key, z, replace(z, etapy=tuple(etapy), pending=""))
        if sprawdzenie and not self.api.ilosc(k, z.ident, oferta.ilosc, True):
            return WynikPresta(
                oferta.sku,
                "Nieaktywne · sprawdź ilość",
                "Aktualna ilość w sklepie jest inna. Nie nadpisano jej.",
                z.ident,
            )
        for nr, url in enumerate(oferta.zdjecia):
            phase = f"zdjecie:{nr}"
            if phase in etapy:
                continue
            if sprawdzenie or stop():
                return WynikPresta(
                    oferta.sku,
                    "Nieaktywne · do uzupełnienia",
                    "Nie przesłano wszystkich zdjęć. Wysyłka może dokończyć "
                    "tylko niepróbowane etapy.",
                    z.ident,
                )
            image = images[nr] if images else self.obrazy.pobierz_obraz(url)
            z = self._zmien(key, z, replace(z, etapy=tuple(etapy), pending=phase))
            image_id = self.api.zdjecie(k, z.ident, image.dane)
            etapy.append(phase)
            z = self._zmien(
                key,
                z,
                replace(z, etapy=tuple(etapy), pending="", obrazy=z.obrazy + ((nr, image_id),)),
            )
        if not self.api.potwierdz(k, z.ident, oferta, tuple(ident for _, ident in z.obrazy)):
            return WynikPresta(
                oferta.sku,
                "Sprawdź wynik",
                "Nie potwierdzono końcowych ustawień produktu.",
                z.ident,
            )
        return WynikPresta(
            oferta.sku,
            "Nieaktywne",
            "Produkt, cena netto, ilość i zdjęcia przesłane. active=0 potwierdzone.",
            z.ident,
        )
