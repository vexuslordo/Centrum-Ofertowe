"""Wąska lista pól PATCH istniejącej oferty; nigdy nie wysyła publication."""

from decimal import Decimal, InvalidOperation

from vexlab.kanaly.nowe_szkice_allegro import NoweSzkiceAPI
from vexlab.przypadki_uzycia.aktualizacja_paczki_allegro import POLA, StanAktualizacji, json_pola
from vexlab.przypadki_uzycia.allegro import BladAllegro, SesjaAllegro
from vexlab.przypadki_uzycia.edycja_ofert_allegro import skrot
from vexlab.przypadki_uzycia.zapis_szkicu_allegro import PrzyjecieZapisu


class AktualizacjaPaczkiAPI(NoweSzkiceAPI):
    @staticmethod
    def _sprawdz_pola(pola: dict[str, object]) -> None:
        if not pola or not set(pola) <= POLA.keys():
            raise BladAllegro("POLA", "Dozwolone są wyłącznie pola aktualizacji z paczki.")

    def zmien_szkic(
        self, sesja: SesjaAllegro, ident: str, pola: dict[str, object]
    ) -> PrzyjecieZapisu:
        self._sprawdz_pola(pola)
        fields = dict(pola)
        # GET zawiera także pola tylko do odczytu; nie odsyłamy ich w PATCH.
        for name, allowed in (("stock", {"available", "unit"}), ("sellingMode", {"price"})):
            value = fields.get(name)
            if value is not None:
                if not isinstance(value, dict):
                    raise BladAllegro("POLA", "Niepoprawne pola ceny lub ilości.")
                fields[name] = {k: v for k, v in value.items() if k in allowed}
        return super().zmien_szkic(sesja, ident, fields)

    def odczytaj_aktualizacje(self, s: SesjaAllegro, ident: str) -> StanAktualizacji:
        raw = self._get(s.srodowisko, s.token, self._sciezka(ident))
        if raw.get("id") != ident:
            raise BladAllegro("ODPOWIEDZ", "Odczytano inne ID oferty.")
        for name in ("sellingMode", "stock", "publication", "external", "description"):
            if raw.get(name) is not None and not isinstance(raw[name], dict):
                raise BladAllegro("ODPOWIEDZ", "Niepoprawne dane odczytanej oferty.")
        sections = (raw.get("description") or {}).get("sections") or []
        if not isinstance(sections, list) or any(
            not isinstance(section, dict)
            or not isinstance(section.get("items"), list)
            or any(not isinstance(item, dict) for item in section["items"])
            for section in sections
        ):
            raise BladAllegro("ODPOWIEDZ", "Niepoprawny układ opisu oferty.")
        data = {k: v for k, v in raw.items() if k not in {"updatedAt", "validation"}}
        images = data.get("images")
        if not isinstance(images, list):
            raise BladAllegro("ODPOWIEDZ", "Brak prawidłowej galerii oferty.")
        data["images"] = [x.get("url") if isinstance(x, dict) else x for x in images]
        if any(not isinstance(x, str) for x in data["images"]):
            raise BladAllegro("ODPOWIEDZ", "Niepoprawny adres zdjęcia oferty.")
        mode = data.get("sellingMode") or {}
        price = mode.get("price") or {}
        if not isinstance(price, dict):
            raise BladAllegro("ODPOWIEDZ", "Niepoprawne dane ceny oferty.")
        if price.get("amount") is not None:
            try:
                amount = Decimal(str(price["amount"]))
                if not amount.is_finite():
                    raise ValueError("cena")
                data["sellingMode"] = {**mode, "price": {**price, "amount": format(amount, ".2f")}}
            except (InvalidOperation, ValueError):
                raise BladAllegro("ODPOWIEDZ", "Niepoprawna cena odczytanej oferty.") from None
        return StanAktualizacji(
            ident,
            skrot([s.srodowisko.value, s.konto.id]),
            (raw.get("external") or {}).get("id") or "",
            (raw.get("publication") or {}).get("status") or "",
            json_pola(data),
        )
