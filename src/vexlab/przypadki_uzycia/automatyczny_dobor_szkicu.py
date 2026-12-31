"""Dopasowanie katalogowe po EAN; kategorie nowych produktów wyłącznie ręczne."""

from dataclasses import replace

from vexlab.domena.produkt import NieprawidlowyProdukt, sprawdz_ean
from vexlab.przypadki_uzycia.allegro import BladAllegro, SesjaAllegro
from vexlab.przypadki_uzycia.nowe_szkice_allegro import (
    NoweSzkiceAllegro,
    PlanNowegoSzkicu,
    ProduktSzkicu,
    UstawieniaSzkicu,
)
from vexlab.przypadki_uzycia.paczki_ofert import OfertaPodglad


class AutomatycznyDoborSzkicu:
    def __init__(self, serwis: NoweSzkiceAllegro) -> None:
        self.serwis = serwis

    def _istniejacy(self, s: SesjaAllegro, o: OfertaPodglad) -> ProduktSzkicu | None:
        if not o.ean:
            return None
        try:
            sprawdz_ean(o.ean)
        except NieprawidlowyProdukt:
            raise BladAllegro(
                "DOBOR", "Nieprawidłowy EAN. Popraw go przed automatycznym doborem."
            ) from None
        candidates = {p.id: p for p in self.serwis.api.znajdz_produkty(s, o.ean, True)}
        if len(candidates) > 1:
            raise BladAllegro(
                "DOBOR", "Kilka produktów Allegro dla tego EAN. Wybierz produkt ręcznie."
            )
        return self.serwis.api.produkt_szkicu(s, next(iter(candidates))) if candidates else None

    @staticmethod
    def _ustawienia(u: UstawieniaSzkicu, product: ProduktSzkicu) -> UstawieniaSzkicu:
        params = {p.id: p for p in product.parametry if not p.produktowy}
        values = tuple(
            (ident, value)
            for ident, value in u.wartosci
            if ident in params
            and (params[ident].typ != "dictionary" or value.strip() in dict(params[ident].slownik))
        )
        return replace(
            u,
            produkt=product.id,
            nowy=False,
            kategoria="",
            wartosci=values,
            zrodla=(),
            automatyczny=True,
        )

    def przygotuj(self, s: SesjaAllegro, o: OfertaPodglad, u: UstawieniaSzkicu) -> PlanNowegoSzkicu:
        self.serwis._sesja(s)
        if u.produkt and not u.nowy:
            return self.serwis.przygotuj(s, o, u)
        if self.serwis.rejestr.odczytaj(self.serwis.klucz(s, o.sku)) is not None:
            return self.serwis.przygotuj(s, o, replace(u, automatyczny=False))
        try:
            product = None if u.pomin_ean else self._istniejacy(s, o)
            if product is None:
                if u.nowy and u.kategoria:
                    return self.serwis.przygotuj(s, o, u)
                return PlanNowegoSzkicu(
                    o,
                    u,
                    s.konto.id,
                    s.srodowisko.value,
                    self.serwis.czas.teraz(),
                    None,
                    ("Nie dopasowano produktu katalogowego po EAN. Wybierz kategorię ręcznie.",),
                )
            return self.serwis.przygotuj(s, o, self._ustawienia(u, product))
        except BladAllegro as exc:
            if exc.kod in {"AUTORYZACJA", "UPRAWNIENIA", "WYGASLA", "LIMIT", "SIEC"}:
                raise
            return PlanNowegoSzkicu(
                o,
                u,
                s.konto.id,
                s.srodowisko.value,
                self.serwis.czas.teraz(),
                None,
                (str(exc),),
            )

    def przygotuj_reczny(
        self, s: SesjaAllegro, o: OfertaPodglad, u: UstawieniaSzkicu
    ) -> PlanNowegoSzkicu:
        self.serwis._sesja(s)
        if (
            not u.nowy
            or u.pomin_ean
            or self.serwis.rejestr.odczytaj(self.serwis.klucz(s, o.sku)) is not None
        ):
            return self.serwis.przygotuj(s, o, u)
        try:
            product = self._istniejacy(s, o)
            if product is not None:
                return self.serwis.przygotuj(s, o, self._ustawienia(u, product))
        except BladAllegro as exc:
            if exc.kod in {"AUTORYZACJA", "UPRAWNIENIA", "WYGASLA", "LIMIT", "SIEC"}:
                raise
            return PlanNowegoSzkicu(
                o, u, s.konto.id, s.srodowisko.value, self.serwis.czas.teraz(), None, (str(exc),)
            )
        return self.serwis.przygotuj(s, o, u)

    def istniejacy_przed_zapisem(self, s: SesjaAllegro, p: PlanNowegoSzkicu) -> PlanNowegoSzkicu:
        if not p.ustawienia.nowy or p.ustawienia.pomin_ean:
            return p
        # Rejestr ma pierwszeństwo: żadnego zmieniania planu niepewnego POST.
        if self.serwis.rejestr.odczytaj(self.serwis.klucz(s, p.oferta.sku)) is not None:
            return p
        product = self._istniejacy(s, p.oferta)
        if product is None:
            return p
        plan = self.serwis.przygotuj(s, p.oferta, self._ustawienia(p.ustawienia, product))
        if plan.bledy:
            raise BladAllegro(
                "DOBOR",
                "Dopasowano istniejący produkt, ale wymaga poprawy: " + "; ".join(plan.bledy),
            )
        return plan
