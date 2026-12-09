"""Producent jest odrębnym rejestrem, nie Dostawcą ani PodmiotemGPSR."""

import re
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from typing import Self
from uuid import UUID

from vexlab.domena.produkt import BladKatalogu

KODY_KRAJOW = frozenset(
    [
        "AD",
        "AE",
        "AF",
        "AG",
        "AI",
        "AL",
        "AM",
        "AO",
        "AQ",
        "AR",
        "AS",
        "AT",
        "AU",
        "AW",
        "AX",
        "AZ",
        "BA",
        "BB",
        "BD",
        "BE",
        "BF",
        "BG",
        "BH",
        "BI",
        "BJ",
        "BL",
        "BM",
        "BN",
        "BO",
        "BQ",
        "BR",
        "BS",
        "BT",
        "BV",
        "BW",
        "BY",
        "BZ",
        "CA",
        "CC",
        "CD",
        "CF",
        "CG",
        "CH",
        "CI",
        "CK",
        "CL",
        "CM",
        "CN",
        "CO",
        "CR",
        "CU",
        "CV",
        "CW",
        "CX",
        "CY",
        "CZ",
        "DE",
        "DJ",
        "DK",
        "DM",
        "DO",
        "DZ",
        "EC",
        "EE",
        "EG",
        "EH",
        "ER",
        "ES",
        "ET",
        "FI",
        "FJ",
        "FK",
        "FM",
        "FO",
        "FR",
        "GA",
        "GB",
        "GD",
        "GE",
        "GF",
        "GG",
        "GH",
        "GI",
        "GL",
        "GM",
        "GN",
        "GP",
        "GQ",
        "GR",
        "GS",
        "GT",
        "GU",
        "GW",
        "GY",
        "HK",
        "HM",
        "HN",
        "HR",
        "HT",
        "HU",
        "ID",
        "IE",
        "IL",
        "IM",
        "IN",
        "IO",
        "IQ",
        "IR",
        "IS",
        "IT",
        "JE",
        "JM",
        "JO",
        "JP",
        "KE",
        "KG",
        "KH",
        "KI",
        "KM",
        "KN",
        "KP",
        "KR",
        "KW",
        "KY",
        "KZ",
        "LA",
        "LB",
        "LC",
        "LI",
        "LK",
        "LR",
        "LS",
        "LT",
        "LU",
        "LV",
        "LY",
        "MA",
        "MC",
        "MD",
        "ME",
        "MF",
        "MG",
        "MH",
        "MK",
        "ML",
        "MM",
        "MN",
        "MO",
        "MP",
        "MQ",
        "MR",
        "MS",
        "MT",
        "MU",
        "MV",
        "MW",
        "MX",
        "MY",
        "MZ",
        "NA",
        "NC",
        "NE",
        "NF",
        "NG",
        "NI",
        "NL",
        "NO",
        "NP",
        "NR",
        "NU",
        "NZ",
        "OM",
        "PA",
        "PE",
        "PF",
        "PG",
        "PH",
        "PK",
        "PL",
        "PM",
        "PN",
        "PR",
        "PS",
        "PT",
        "PW",
        "PY",
        "QA",
        "RE",
        "RO",
        "RS",
        "RU",
        "RW",
        "SA",
        "SB",
        "SC",
        "SD",
        "SE",
        "SG",
        "SH",
        "SI",
        "SJ",
        "SK",
        "SL",
        "SM",
        "SN",
        "SO",
        "SR",
        "SS",
        "ST",
        "SV",
        "SX",
        "SY",
        "SZ",
        "TC",
        "TD",
        "TF",
        "TG",
        "TH",
        "TJ",
        "TK",
        "TL",
        "TM",
        "TN",
        "TO",
        "TR",
        "TT",
        "TV",
        "TW",
        "TZ",
        "UA",
        "UG",
        "UM",
        "US",
        "UY",
        "UZ",
        "VA",
        "VC",
        "VE",
        "VG",
        "VI",
        "VN",
        "VU",
        "WF",
        "WS",
        "YE",
        "YT",
        "ZA",
        "ZM",
        "ZW",
    ]
)
MAX_LOGO = 128 * 1024


class NieprawidlowyProducent(BladKatalogu):
    pass


class ProducentNieIstnieje(BladKatalogu):
    pass


class ProducentNieaktywny(BladKatalogu):
    pass


@dataclass(frozen=True)
class Producent:
    id: UUID
    nazwa: str
    aktywny: bool = True
    wersja: int = 1
    strona_www: str = ""
    kraj: str = ""
    email: str = ""
    telefon: str = ""
    logo: bytes = field(default=b"", repr=False)
    aktualizacja_utc: str = ""

    def __post_init__(self) -> None:
        if not self.nazwa.strip() or self.nazwa != self.nazwa.strip():
            raise NieprawidlowyProducent("Podaj niepustą nazwę producenta bez skrajnych odstępów.")
        if self.strona_www and (
            len(self.strona_www) > 2048
            or not re.fullmatch(
                r"https://(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
                r"[A-Za-z]{2,63}(?::443)?(?:/[^\s?#@]*)?",
                self.strona_www,
            )
        ):
            raise NieprawidlowyProducent(
                "Wpisz adres HTTPS strony producenta bez danych logowania i parametrów."
            )
        if self.kraj and self.kraj not in KODY_KRAJOW:
            raise NieprawidlowyProducent("Wybierz kraj z listy kodów ISO.")
        if self.email and (
            len(self.email.encode("utf-8")) > 254
            or not re.fullmatch(
                r"[^@\s\x00-\x1f]{1,64}@"
                r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}",
                self.email,
            )
        ):
            raise NieprawidlowyProducent("Wpisz poprawny adres e-mail albo pozostaw pusty.")
        if self.telefon and (
            len(self.telefon) > 40
            or not re.fullmatch(r"[0-9+(). -]+", self.telefon)
            or self.telefon.count("+") > 1
            or ("+" in self.telefon and not self.telefon.startswith("+"))
            or not 3 <= sum(c.isdigit() for c in self.telefon) <= 20
        ):
            raise NieprawidlowyProducent("Wpisz poprawny telefon albo pozostaw pusty.")
        if (
            not isinstance(self.logo, bytes)
            or len(self.logo) > MAX_LOGO
            or (self.logo and not self.logo.startswith(b"\x89PNG\r\n\x1a\n"))
        ):
            raise NieprawidlowyProducent("Logo musi być przygotowanym PNG do 128 KiB.")
        if self.aktualizacja_utc:
            try:
                if len(self.aktualizacja_utc) > 40 or datetime.fromisoformat(
                    self.aktualizacja_utc
                ).utcoffset() != timedelta(0):
                    raise ValueError()
            except ValueError:
                raise NieprawidlowyProducent("Nieprawidłowa data aktualizacji UTC.") from None
        if self.wersja < 1:
            raise NieprawidlowyProducent("Nieprawidłowa wersja producenta.")

    def zmien(
        self,
        nazwa: str,
        aktywny: bool,
        strona_www: str | None = None,
        *,
        kraj: str | None = None,
        email: str | None = None,
        telefon: str | None = None,
        logo: bytes | None = None,
        aktualizacja_utc: str | None = None,
    ) -> Self:
        return replace(
            self,
            nazwa=nazwa,
            aktywny=aktywny,
            kraj=self.kraj if kraj is None else kraj,
            email=self.email if email is None else email,
            telefon=self.telefon if telefon is None else telefon,
            logo=self.logo if logo is None else logo,
            aktualizacja_utc=self.aktualizacja_utc
            if aktualizacja_utc is None
            else aktualizacja_utc,
            wersja=self.wersja + 1,
            strona_www=self.strona_www if strona_www is None else strona_www,
        )
