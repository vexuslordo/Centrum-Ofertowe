"""Przebieg serii: osobny wynik SKU, bez ponawiania niepewnego zapisu."""

import re
from collections.abc import Callable
from dataclasses import dataclass, replace

from vexlab.przypadki_uzycia.allegro import BladAllegro, SesjaAllegro
from vexlab.przypadki_uzycia.automatyczny_dobor_szkicu import AutomatycznyDoborSzkicu
from vexlab.przypadki_uzycia.bledy import BladScenariuszaKatalogu
from vexlab.przypadki_uzycia.duplikaty_allegro import SprawdzDuplikatyAllegro, opis_duplikatow
from vexlab.przypadki_uzycia.katalog_uzytkownika import KatalogUzytkownika
from vexlab.przypadki_uzycia.nowe_szkice_allegro import (
    USTAWIENIA_DO_SPRAWDZENIA,
    NiezgodneDaneSzkicu,
    NoweSzkiceAllegro,
    PlanNowegoSzkicu,
    WynikTworzenia,
)
from vexlab.rdzen.kontrakty import BladTechniczny

ZAPISANE = frozenset(
    {
        "Utworzono szkic",
        "Szkic kompletny",
        "Szkic do poprawy",
        USTAWIENIA_DO_SPRAWDZENIA,
    }
)


def zatrzymuje_serie(blad: BladAllegro) -> bool:
    """Awaria wspólnego dostępu lub trwałości; nie błąd danych pojedynczej oferty."""
    if blad.kod in {
        "WYGASLA",
        "AUTORYZACJA",
        "UPRAWNIENIA",
        "LIMIT",
        "SIEC",
        "NIEZNANY",
        "REJESTR",
        "KONTO",
    }:
        return True
    statuses = (int(code) for code in re.findall(r"\bHTTP\s+(\d{3})\b", str(blad)))
    return any(code in {401, 403, 429} or code >= 500 for code in statuses)


def kategoria_bledu(blad: BladAllegro) -> str:
    if blad.kod == "ODRZUCONO":
        return "Odrzucono"
    if blad.kod in {"PLAN", "WALIDACJA", "PRODUKT", "PARAMETRY", "ZDJECIE", "GPSR", "VAT", "DOBOR"}:
        return "Do poprawy"
    return "Wymaga sprawdzenia"


@dataclass(frozen=True)
class ZlecenieSeriiSzkicow:
    sesja: SesjaAllegro
    plany: tuple[PlanNowegoSzkicu, ...]
    indeksy: tuple[int, ...]
    poprzednie: tuple[WynikTworzenia, ...]
    do_utworzenia: frozenset[int]
    producent: str
    sprawdzenie: bool


@dataclass(frozen=True)
class ObserwatorSeriiSzkicow:
    stop: Callable[[], bool]
    nieaktualne: Callable[[], bool]
    postep: Callable[[int, str], None]
    lokalny_komunikat: Callable[[str], None]
    katalog_zmieniony: Callable[[], None]
    postep_etapu: Callable[[str, int, int], None] | None = None

    plan_zmieniony: Callable[[int, PlanNowegoSzkicu], None] | None = None

    wynik_pozycji: Callable[[int, WynikTworzenia], None] | None = None
    rozpoczeto_pozycje: Callable[[int], None] | None = None

    def etap(self, nazwa: str, zakonczone: int, razem: int) -> None:
        if self.postep_etapu is not None:
            self.postep_etapu(nazwa, zakonczone, razem)


class WyslijSerieSzkicow:
    def __init__(
        self,
        serwis: NoweSzkiceAllegro,
        katalog: KatalogUzytkownika | None,
        duplikaty: SprawdzDuplikatyAllegro | None,
    ) -> None:
        self.serwis, self.katalog, self.duplikaty = serwis, katalog, duplikaty

    def _katalog(
        self,
        z: ZlecenieSeriiSzkicow,
        o: ObserwatorSeriiSzkicow,
    ) -> dict[str, str]:
        if self.katalog is None or z.sprawdzenie or not z.do_utworzenia:
            return {}
        plany = tuple(p for i, p in enumerate(z.plany) if i in z.do_utworzenia)

        def postep(numer: int, sku: str) -> None:
            o.etap("Katalog lokalny", numer - 1, len(plany))
            o.postep(numer, sku)

        report, problemy = self.katalog.z_ofert_czesciowo(plany, z.producent, o.stop, postep)
        o.etap("Katalog lokalny", len(plany), len(plany))
        if report is not None:
            o.lokalny_komunikat(report.tekst)
            o.katalog_zmieniony()
        return dict(problemy)

    def _oferta(
        self,
        z: ZlecenieSeriiSzkicow,
        p: PlanNowegoSzkicu,
        o: ObserwatorSeriiSzkicow,
        plany: list[PlanNowegoSzkicu],
        indeks: int,
    ) -> WynikTworzenia:
        if (
            not z.sprawdzenie
            and self.duplikaty is not None
            and self.serwis.rejestr.odczytaj(self.serwis.klucz(z.sesja, p.oferta.sku)) is None
        ):
            items = self.duplikaty.sprawdz(z.sesja, (p.oferta,))[0]
            if items:
                return WynikTworzenia(
                    p.oferta.sku, "Już na Allegro", opis_duplikatow(items), items[0].ident
                )
        dobor = AutomatycznyDoborSzkicu(self.serwis)

        def aktualizuj(plan: PlanNowegoSzkicu) -> None:
            nonlocal p
            if plan != p:
                p = plany[indeks] = plan
                if o.plan_zmieniony is not None:
                    o.plan_zmieniony(indeks, plan)

        if z.sprawdzenie:
            wynik = self.serwis.sprawdz(z.sesja, p)
        else:
            aktualizuj(dobor.istniejacy_przed_zapisem(z.sesja, p))
            try:
                wynik = self.serwis.utworz(z.sesja, p, o.stop)
            except BladAllegro as exc:
                # Wyłącznie pewne odrzucenie 422; nigdy timeout/unknown/401/429.
                if (
                    exc.kod != "ODRZUCONO"
                    or not re.search(r"\bHTTP\s+422\b", str(exc))
                    or not p.ustawienia.nowy
                    or o.stop()
                ):
                    raise
                nowy_plan = dobor.istniejacy_przed_zapisem(z.sesja, p)
                if nowy_plan is p or nowy_plan.ustawienia.nowy:
                    raise
                aktualizuj(nowy_plan)
                wynik = self.serwis.utworz(z.sesja, p, o.stop)
        if self.katalog is not None and wynik.ident and wynik.stan in ZAPISANE:
            try:
                self.katalog.powiaz(
                    p.oferta.sku, z.sesja.konto.id, z.sesja.srodowisko.value, wynik.ident
                )
            except (BladScenariuszaKatalogu, BladTechniczny) as exc:
                o.lokalny_komunikat(
                    "Oferta zapisana w Allegro; powiązanie lokalne wymaga poprawy: " + str(exc)
                )
        return wynik

    def _blad(
        self, z: ZlecenieSeriiSzkicow, p: PlanNowegoSzkicu, exc: BladAllegro
    ) -> WynikTworzenia:
        ident = ""
        try:
            proba = self.serwis.rejestr.odczytaj(self.serwis.klucz(z.sesja, p.oferta.sku))
            if proba is not None:
                ident = proba.ident
        except (BladAllegro, OSError):
            pass  # Wynik zdalny pozostaje niepewny; nie ponawiamy POST.
        return WynikTworzenia(
            p.oferta.sku,
            kategoria_bledu(exc),
            str(exc),
            ident,
            odczytany_szkic=isinstance(exc, NiezgodneDaneSzkicu),
        )

    def wykonaj(
        self,
        z: ZlecenieSeriiSzkicow,
        o: ObserwatorSeriiSzkicow,
    ) -> tuple[WynikTworzenia, ...]:
        powod = ""
        try:
            lokalne_bledy = self._katalog(z, o)
        except BladScenariuszaKatalogu as exc:
            lokalne_bledy = {
                p.oferta.sku: str(exc) for i, p in enumerate(z.plany) if i in z.do_utworzenia
            }
        except BladTechniczny as exc:
            lokalne_bledy = {}
            powod = "Błąd zapisu katalogu lokalnego: " + str(exc)
        wynik = []
        aktualne_plany = list(z.plany)
        etap = "Sprawdzanie wyników" if z.sprawdzenie else "Wysyłka szkiców Allegro"
        razem = sum(i in z.indeksy for i in range(len(z.plany)))
        zakonczone = 0
        if not o.stop():
            o.etap(etap, 0, razem)
        for i, p in enumerate(z.plany):
            if i in z.indeksy:
                o.postep(i + 1, p.oferta.sku)
            if i not in z.indeksy:
                wynik.append(
                    z.poprzednie[i]
                    if i < len(z.poprzednie)
                    else WynikTworzenia(p.oferta.sku, "Pominięto", "Poza zakresem wysyłki.")
                )
            elif i < len(z.poprzednie) and (
                (not z.sprawdzenie and i not in z.do_utworzenia)
                or (
                    z.sprawdzenie
                    and z.poprzednie[i].stan in {"Odrzucono", "Do poprawy"}
                    and self.serwis.rejestr.odczytaj(self.serwis.klucz(z.sesja, p.oferta.sku))
                    is None
                )
            ):
                wynik.append(z.poprzednie[i])
            elif o.stop() or powod:
                reason = (
                    "Zmieniło się połączenie z kontem Allegro. Otwórz paczkę ponownie."
                    if o.nieaktualne()
                    else "Zatrzymano serię na Twoje polecenie."
                    if o.stop()
                    else powod
                )
                wynik.append(WynikTworzenia(p.oferta.sku, "Wstrzymano", "Nie wysłano: " + reason))
            elif p.bledy or p.oferta.sku in lokalne_bledy:
                error = lokalne_bledy.get(p.oferta.sku) or "; ".join(p.bledy)
                wynik.append(WynikTworzenia(p.oferta.sku, "Do poprawy", error))
            else:
                try:
                    if o.rozpoczeto_pozycje is not None:
                        o.rozpoczeto_pozycje(i)
                    wynik.append(self._oferta(z, p, o, aktualne_plany, i))
                    # Niepewny wynik dotyczy tego SKU. Jego rejestr i blokada pozostają.
                except BladAllegro as exc:
                    wynik.append(self._blad(z, aktualne_plany[i], exc))
                    if zatrzymuje_serie(exc):
                        powod = f"Problem wspólny podczas oferty {p.oferta.sku}: {exc}"
            if i in z.indeksy:
                zakonczone += 1
                if o.wynik_pozycji is not None:
                    o.wynik_pozycji(i, wynik[-1])
                if not o.stop():
                    o.etap(etap, zakonczone, razem)
        przed_przelicznikami = tuple(wynik)
        if not z.sprawdzenie:
            self._przeliczniki(replace(z, plany=tuple(aktualne_plany)), o, wynik, powod)
        if o.wynik_pozycji is not None:
            for i in z.indeksy:
                if 0 <= i < len(wynik) and wynik[i] != przed_przelicznikami[i]:
                    o.wynik_pozycji(i, wynik[i])
        return tuple(wynik)

    def _przeliczniki(
        self,
        z: ZlecenieSeriiSzkicow,
        o: ObserwatorSeriiSzkicow,
        wyniki: list[WynikTworzenia],
        powod: str,
    ) -> None:
        indeksy = tuple(
            i
            for i in z.indeksy
            if i < len(z.plany)
            and i < len(wyniki)
            and z.plany[i].ustawienia.przelicznik
            and wyniki[i].ident
            and wyniki[i].stan in ZAPISANE | {"Przetwarzanie"}
        )
        for numer, i in enumerate(indeksy):
            if i >= len(z.plany) or i >= len(wyniki) or not z.plany[i].ustawienia.przelicznik:
                continue
            if o.stop() or o.nieaktualne():
                break
            o.etap("Przelicznik cen", numer, len(indeksy))
            if not wyniki[i].ident or wyniki[i].stan not in ZAPISANE | {"Przetwarzanie"}:
                continue
            if powod:
                wyniki[i] = replace(
                    wyniki[i],
                    komunikat=wyniki[i].komunikat
                    + " Przelicznik cen wymaga sprawdzenia po wznowieniu połączenia. "
                    + powod,
                )
                continue
            o.postep(i + 1, "Przelicznik cen · " + z.plany[i].oferta.sku)
            try:
                wyniki[i] = self.serwis.dokoncz_przelicznik(z.sesja, z.plany[i], o.stop)
            except BladAllegro as exc:
                wyniki[i] = replace(
                    wyniki[i], komunikat=wyniki[i].komunikat + " Przelicznik cen: " + str(exc)
                )
                if zatrzymuje_serie(exc):
                    powod = str(exc)

        if indeksy and not o.stop() and not o.nieaktualne():
            o.etap("Przelicznik cen", len(indeksy), len(indeksy))
