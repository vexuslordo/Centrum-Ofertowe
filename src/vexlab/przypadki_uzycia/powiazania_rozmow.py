"""Lokalny kontekst rozmowy, bez zmiany kupującego zamówienia Allegro."""

from dataclasses import dataclass
from hashlib import sha256
from threading import RLock
from typing import Protocol
from uuid import UUID

from vexlab.przypadki_uzycia.allegro import BladAllegro, CzasMonotoniczny, SesjaAllegro
from vexlab.przypadki_uzycia.wiadomosci_allegro import WatekAllegro, sprawdz_id
from vexlab.przypadki_uzycia.zamowienia_allegro import StronaZamowien, ZamowienieAllegro


@dataclass(frozen=True)
class KontekstRozmowy:
    srodowisko: str
    konto: str
    watek: str
    rozmowca: str  # SHA-256 loginu zwróconego przez API, nie zapisujemy kontaktów.


@dataclass(frozen=True)
class PowiazanieZamowienia:
    zamowienie: str
    kupujacy: str


class MagazynPowiazan(Protocol):
    def lista(self, k: KontekstRozmowy) -> tuple[PowiazanieZamowienia, ...]: ...
    def zapisz(self, k: KontekstRozmowy, p: PowiazanieZamowienia) -> None: ...
    def usun(self, k: KontekstRozmowy, ident: str) -> None: ...
    def zapisz_wiele(self, k: KontekstRozmowy, rows: tuple[PowiazanieZamowienia, ...]) -> None: ...


@dataclass(frozen=True)
class DopasowaneZamowienia:
    strona: StronaZamowien
    powiazania: tuple[PowiazanieZamowienia, ...]


class APIZamowienKlienta(Protocol):
    def zamowienia_klienta(self, s: SesjaAllegro, login: str, offset: int) -> StronaZamowien: ...
    def szczegoly_zamowienia(self, s: SesjaAllegro, ident: str) -> ZamowienieAllegro: ...


class MiniaturyOfert(Protocol):
    def miniatura(self, s: SesjaAllegro, ident: str) -> bytes: ...


class PowiazZamowienieRozmowy:
    def __init__(
        self,
        api: APIZamowienKlienta,
        zapis: MagazynPowiazan,
        czas: CzasMonotoniczny,
        *,
        miniatury: MiniaturyOfert | None = None,
    ):
        self._blokada = RLock()
        self._pominiete: dict[KontekstRozmowy, set[str]] = {}
        self.miniatury = miniatury
        self.api, self.zapis, self.czas = api, zapis, czas

    def kontekst(self, s: SesjaAllegro, w: WatekAllegro) -> KontekstRozmowy:
        if self.czas.teraz() >= s.wygasa:
            raise BladAllegro("WYGASLA", "Połącz konto Allegro ponownie.")
        if s.aplikacja is None or not s.aplikacja.odczyt_wiadomosci:
            raise BladAllegro("UPRAWNIENIA", "Włącz odczyt wiadomości i połącz konto ponownie.")
        sprawdz_id(w.id)
        if not w.login.strip() or len(w.login) > 200:
            raise BladAllegro("KLIENT", "Rozmowa nie zawiera loginu kupującego.")
        return KontekstRozmowy(
            s.srodowisko.value, s.konto.id, w.id, sha256(w.login.casefold().encode()).hexdigest()
        )

    def _odczyt(self, s: SesjaAllegro) -> None:
        if s.aplikacja is None or not s.aplikacja.odczyt_zamowien:
            raise BladAllegro(
                "UPRAWNIENIA",
                "Włącz Odczyt zamówień w Integracje → Allegro i połącz konto ponownie.",
            )

    def lista(self, s: SesjaAllegro, w: WatekAllegro) -> tuple[PowiazanieZamowienia, ...]:
        return self.zapis.lista(self.kontekst(s, w))

    def kandydaci(self, s: SesjaAllegro, w: WatekAllegro, offset: int = 0) -> StronaZamowien:
        self.kontekst(s, w)
        self._odczyt(s)
        if type(offset) is not int or not 0 <= offset <= 20000 or offset % 20:
            raise BladAllegro("ZAKRES", "Niepoprawny zakres zamówień.")
        page = self.api.zamowienia_klienta(s, w.login, offset)
        if any(r.kupujacy.casefold() != w.login.casefold() for r in page.pozycje):
            raise BladAllegro(
                "KLIENT", "Allegro zwróciło zamówienie innego klienta. Odśwież listę."
            )
        return page

    def szczegoly(self, s: SesjaAllegro, w: WatekAllegro, ident: str) -> ZamowienieAllegro:
        k = self.kontekst(s, w)
        self._odczyt(s)
        try:
            if str(UUID(ident)) != ident:
                raise ValueError
        except ValueError:
            raise BladAllegro("ID", "Podaj pełny identyfikator zamówienia Allegro.") from None
        row = self.api.szczegoly_zamowienia(s, ident)
        if row.id != ident or row.kupujacy.casefold() != w.login.casefold() or not row.kupujacy_id:
            raise BladAllegro(
                "KLIENT", "Nie potwierdzono kupującego tego zamówienia. Nie zapisano powiązania."
            )
        existing = self.zapis.lista(k)
        if any(p.kupujacy != row.kupujacy_id for p in existing):
            raise BladAllegro(
                "KLIENT",
                "Identyfikator kupującego różni się od zapamiętanego. Nie zmieniono powiązań.",
            )
        return row

    def powiaz(self, s: SesjaAllegro, w: WatekAllegro, ident: str) -> ZamowienieAllegro:
        row = self.szczegoly(s, w, ident)
        k = self.kontekst(s, w)
        with self._blokada:
            self.zapis.zapisz(k, PowiazanieZamowienia(row.id, row.kupujacy_id))
            if k in self._pominiete:
                self._pominiete[k].discard(row.id)
        return row

    def dopasuj_automatycznie(
        self,
        s: SesjaAllegro,
        w: WatekAllegro,
        offset: int = 0,
        *,
        pomin: tuple[str, ...] = (),
    ) -> DopasowaneZamowienia:
        """Weryfikuje stronę klienta przed jednym atomowym lokalnym zapisem."""
        page = self.kandydaci(s, w, offset)
        verified = tuple(self.szczegoly(s, w, row.id) for row in page.pozycje)
        if len({row.kupujacy_id for row in verified}) > 1:
            raise BladAllegro(
                "KLIENT", "Zamówienia mają różne identyfikatory kupującego. Nie zapisano powiązań."
            )
        k = self.kontekst(s, w)
        with self._blokada:
            excluded = self._pominiete.get(k, set()) | set(pomin)
            rows = tuple(
                PowiazanieZamowienia(row.id, row.kupujacy_id)
                for row in verified
                if row.id not in excluded
            )
            if rows:
                self.zapis.zapisz_wiele(k, rows)
            return DopasowaneZamowienia(StronaZamowien(verified, page.razem), self.zapis.lista(k))

    def odlacz(self, s: SesjaAllegro, w: WatekAllegro, ident: str) -> None:
        k = self.kontekst(s, w)
        with self._blokada:
            self.zapis.usun(k, ident)
            self._pominiete.setdefault(k, set()).add(ident)
