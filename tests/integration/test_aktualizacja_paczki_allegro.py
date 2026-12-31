"""Aktualizacja paczką zmienia wybrane pola i nigdy nie tworzy nowej oferty."""

import json
from dataclasses import replace

import pytest

from tests.integration.test_zapis_szkicu_allegro import Czas
from vexlab.adaptery.rejestr_zapisow_allegro import RejestrZapisowJSON
from vexlab.przypadki_uzycia.aktualizacja_paczki_allegro import (
    AktualizujPaczkeAllegro,
    StanAktualizacji,
    json_pola,
)
from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.duplikaty_allegro import IstniejacaOferta, SprawdzDuplikatyAllegro
from vexlab.przypadki_uzycia.edycja_ofert_allegro import EdytujOfertyAllegro, skrot
from vexlab.przypadki_uzycia.zapis_szkicu_allegro import PrzyjecieZapisu


@pytest.fixture
def aktualizacja(tmp_path, nowe_szkice_fixture):
    s, offer = nowe_szkice_fixture[3:5]
    data = {
        "id": "123",
        "name": "Stary tytul motocykla",
        "external": {"id": offer.sku},
        "publication": {"status": "ACTIVE"},
        "productSet": [{"product": {"id": "produkt"}}],
        "delivery": {"shippingRates": {"id": "cennik"}},
        "sellingMode": {"format": "BUY_NOW", "price": {"amount": "10.00", "currency": "PLN"}},
        "stock": {"available": 2, "unit": "UNIT"},
        "images": ["https://a.allegroimg.com/old.jpg"],
        "description": {"sections": [{"items": [{"type": "TEXT", "content": "<p>Stary</p>"}]}]},
    }
    base = StanAktualizacji(
        "123", skrot([s.srodowisko.value, s.konto.id]), offer.sku, "ACTIVE", json_pola(data)
    )

    class API:
        current = base
        patches = 0
        uploads = 0
        fields = None
        error = None
        pending = False
        get_hook = None
        matches = (IstniejacaOferta("123", "Stary tytul motocykla", offer.sku, "ACTIVE"),)

        def kandydaci_duplikatow(self, *args):
            return self.matches

        def ean_duplikatu(self, *args):
            return ()

        def odczytaj_aktualizacje(self, *args):
            if self.get_hook:
                self.get_hook()
            return self.current

        def wyslij_zdjecie(self, s, url):
            self.uploads += 1
            return "https://a.allegroimg.com/upload.jpg"

        def zmien_szkic(self, s, ident, fields):
            self.patches += 1
            self.fields = fields
            if self.error:
                raise self.error
            self.current = replace(
                self.current, dane=json_pola({**json.loads(self.current.dane), **fields})
            )
            return PrzyjecieZapisu("op" if self.pending else "")

        def operacja_szkicu(self, *args):
            return not self.pending

    api = API()
    registry = RejestrZapisowJSON(tmp_path / "zapisy")
    service = AktualizujPaczkeAllegro(api, SprawdzDuplikatyAllegro(api), registry, Czas())
    return service, api, registry, s, offer, base


def plan_for(f, fields=frozenset({"name"})):
    service, _, _, s, offer, _ = f
    return service.przygotuj(s, offer, "123", fields, "PLN", 7, lambda: True)


def test_podglad_tylko_odczytuje_i_zapis_zachowuje_id_stan_i_niewybrane_pola(aktualizacja):
    service, api, registry, s, _, base = aktualizacja
    plan = plan_for(aktualizacja)
    assert api.patches == api.uploads == 0
    assert plan.roznice[0][0] == "Tytuł"
    assert service.zapisz(s, plan, lambda: True) == "Zaktualizowano"
    assert set(api.fields) == {"name"}
    before, after = json.loads(base.dane), json.loads(api.current.dane)
    assert {k: v for k, v in before.items() if k != "name"} == {
        k: v for k, v in after.items() if k != "name"
    }
    assert registry.odczytaj(EdytujOfertyAllegro.klucz(s, "123")) is None


def test_cena_ilosc_opis_i_zdjecia_przesylane_dopiero_po_zgodzie(aktualizacja):
    service, api, _, s, offer, _ = aktualizacja
    offer = replace(offer, cena="123.45")
    plan = service.przygotuj(
        s,
        offer,
        "123",
        frozenset({"sellingMode", "stock", "description", "images"}),
        "PLN",
        7,
        lambda: True,
    )
    assert api.uploads == api.patches == 0
    assert service.zapisz(s, plan, lambda: True) == "Zaktualizowano"
    assert api.uploads > 0 and api.patches == 1
    assert api.fields["stock"]["available"] == 7
    assert api.fields["sellingMode"]["price"]["amount"] == "123.45"
    assert "publication" not in api.fields and "productSet" not in api.fields


@pytest.mark.parametrize("variant", ["konto", "wygasla", "bez_zgody", "zmiana", "stara_baza"])
def test_kontekst_i_zmiana_oferty_blokuja_patch(aktualizacja, variant):
    service, api, _, s, _, _ = aktualizacja
    plan = plan_for(aktualizacja)
    if variant == "konto":
        s = replace(s, konto=replace(s.konto, id="inne"))
    elif variant == "wygasla":
        s = replace(s, wygasa=0)
    elif variant == "bez_zgody":
        s = replace(s, aplikacja=None)
    elif variant == "zmiana":
        pass
    else:
        api.current = replace(api.current, dane=json_pola({"name": "Zmieniono"}))
    with pytest.raises(BladAllegro):
        service.zapisz(s, plan, lambda: variant != "zmiana")
    assert api.patches == api.uploads == 0


@pytest.mark.parametrize("error", ["NIEZNANY", "ODRZUCONO"])
def test_timeout_zachowuje_blokade_odmowa_zwalnia(aktualizacja, error):
    service, api, registry, s, _, _ = aktualizacja
    plan = plan_for(aktualizacja)
    api.error = BladAllegro(error, "Wynik testowy")
    with pytest.raises(BladAllegro):
        service.zapisz(s, plan, lambda: True)
    locked = registry.odczytaj(EdytujOfertyAllegro.klucz(s, "123"))
    assert bool(locked) == (error == "NIEZNANY")
    if locked:
        with pytest.raises(BladAllegro):
            service.zapisz(s, plan, lambda: True)
        assert api.patches == 1


def test_async_jawny_odczyt_bez_ponowienia(aktualizacja):
    service, api, registry, s, _, _ = aktualizacja
    plan = plan_for(aktualizacja)
    api.pending = True
    assert service.zapisz(s, plan, lambda: True) == "Sprawdź wynik"
    assert service.sprawdz(s, "123", lambda: True) == "Sprawdź wynik"
    api.pending = False
    assert service.sprawdz(s, "123", lambda: True) == "Zaktualizowano"
    assert api.patches == 1
    assert registry.odczytaj(EdytujOfertyAllegro.klucz(s, "123")) is None


def test_niejednoznaczne_sku_i_tytul_nie_daja_automatycznego_dopasowania(aktualizacja):
    service, api, _, s, offer, _ = aktualizacja
    assert service.automatyczny(offer, service.kandydaci(s, offer, lambda: True)) == "123"
    candidates = (*api.matches, replace(api.matches[0], ident="456"))
    assert service.automatyczny(offer, candidates) == ""
    assert service.automatyczny(offer, (replace(api.matches[0], sku="INNE"),)) == ""
    assert service.automatyczny(offer, ()) == ""


@pytest.mark.parametrize(
    "fields,change",
    [
        (frozenset(), {}),
        (frozenset({"publication"}), {}),
        (frozenset({"description"}), {"opis": "", "sekcje": ()}),
        (frozenset({"sellingMode"}), {"cena": "NaN"}),
    ],
)
def test_puste_i_niedozwolone_dane_nie_wysylaja(aktualizacja, fields, change):
    service, api, _, s, offer, _ = aktualizacja
    with pytest.raises(BladAllegro):
        service.przygotuj(s, replace(offer, **change), "123", fields, "PLN", 1, lambda: True)
    assert api.patches == api.uploads == 0


def test_zmieniona_waluta_i_podrobiony_plan_nie_wysylaja(aktualizacja):
    service, api, _, s, offer, _ = aktualizacja
    with pytest.raises(BladAllegro):
        service.przygotuj(s, offer, "123", frozenset({"sellingMode"}), "EUR", 1, lambda: True)
    plan = plan_for(aktualizacja)
    with pytest.raises(BladAllegro):
        service.zapisz(
            s, replace(plan, pola=json_pola({"publication": {"status": "ACTIVE"}})), lambda: True
        )
    assert api.patches == 0


def test_konflikt_po_przeslaniu_zdjec_nie_zmienia_oferty(aktualizacja):
    service, api, _, s, _, _ = aktualizacja
    plan = plan_for(aktualizacja, frozenset({"images"}))
    original = api.wyslij_zdjecie

    def upload(*args):
        result = original(*args)
        api.current = replace(api.current, dane=json_pola({"name": "Inna edycja"}))
        return result

    api.wyslij_zdjecie = upload
    with pytest.raises(BladAllegro):
        service.zapisz(s, plan, lambda: True)
    assert api.uploads > 0 and api.patches == 0


def test_patch_wysyla_tylko_wskazane_pola_bez_publication(nowe_szkice_fixture):
    from tests.integration.test_zapis_szkicu_allegro import Transport
    from vexlab.kanaly.aktualizacja_paczki_allegro import AktualizacjaPaczkiAPI
    from vexlab.przypadki_uzycia.allegro import OdpowiedzAllegro

    transport = Transport(OdpowiedzAllegro(200, b"{}"))
    api = AktualizacjaPaczkiAPI(transport)
    api.zmien_szkic(
        nowe_szkice_fixture[3],
        "123",
        {
            "sellingMode": {"format": "BUY_NOW", "price": {"amount": "12.00", "currency": "PLN"}},
            "stock": {"available": 3, "unit": "UNIT", "sold": 15},
        },
    )
    method, url, _, body = transport.calls[-1]
    assert method == "PATCH" and url.endswith("/sale/product-offers/123")
    assert json.loads(body) == {
        "sellingMode": {"price": {"amount": "12.00", "currency": "PLN"}},
        "stock": {"available": 3, "unit": "UNIT"},
    }
    with pytest.raises(BladAllegro):
        api.zmien_szkic(nowe_szkice_fixture[3], "123", {"publication": {"status": "ACTIVE"}})
    assert len(transport.calls) == 1


def test_zdjecia_pozostawionego_opisu_sa_w_podgladzie_i_nie_sa_podmieniane(aktualizacja):
    service, api, _, s, _, _ = aktualizacja
    old = json.loads(api.current.dane)
    old_url = old["images"][0]
    old["description"] = {"sections": [{"items": [{"type": "IMAGE", "url": old_url}]}]}
    api.current = replace(api.current, dane=json_pola(old))
    plan = plan_for(aktualizacja, frozenset({"images"}))
    assert old_url in json.loads(plan.pola)["images"]
    assert service.zapisz(s, plan, lambda: True) == "Zaktualizowano"
    result = json.loads(api.current.dane)
    assert result["description"] == old["description"]
    assert old_url in result["images"]


def test_sam_opis_z_nowymi_zdjeciami_wymaga_wyboru_galerii(aktualizacja):
    service, api, _, s, _, _ = aktualizacja
    with pytest.raises(BladAllegro, match="Wybierz także Zdjęcia"):
        plan_for(aktualizacja, frozenset({"description"}))
    assert api.uploads == api.patches == 0


def test_nieprawidlowa_odpowiedz_api_jest_klasyfikowana(nowe_szkice_fixture):
    from tests.integration.test_zapis_szkicu_allegro import Transport
    from vexlab.kanaly.aktualizacja_paczki_allegro import AktualizacjaPaczkiAPI
    from vexlab.przypadki_uzycia.allegro import OdpowiedzAllegro

    data = {"id": "123", "sellingMode": "nieprawidlowe"}
    api = AktualizacjaPaczkiAPI(Transport(OdpowiedzAllegro(200, json.dumps(data).encode())))
    with pytest.raises(BladAllegro) as error:
        api.odczytaj_aktualizacje(nowe_szkice_fixture[3], "123")
    assert error.value.kod == "ODPOWIEDZ"


def test_utrata_odczytu_po_patch_zachowuje_niepewny_wynik(aktualizacja):
    service, api, registry, s, _, _ = aktualizacja
    plan = plan_for(aktualizacja)

    def lose_read():
        if api.patches:
            raise BladAllegro("SIEC", "Odczyt niedostępny")

    api.get_hook = lose_read
    with pytest.raises(BladAllegro) as error:
        service.zapisz(s, plan, lambda: True)
    assert error.value.kod == "NIEZNANY"
    assert registry.odczytaj(EdytujOfertyAllegro.klucz(s, "123")) is not None
    api.get_hook = None
    assert service.sprawdz(s, "123", lambda: True) == "Zaktualizowano"
    assert api.patches == 1


def test_opisowa_paczka_z_zaznaczonymi_zdjeciami_zachowuje_galerie(aktualizacja):
    service, api, _, s, offer, base = aktualizacja
    offer = replace(offer, zdjecia=(), sekcje=(), opis="<p>Nowy opis bez zdjęć</p>")
    plan = service.przygotuj(
        s, offer, "123", frozenset({"description", "images"}), "PLN", 1, lambda: True
    )
    assert "images" not in json.loads(plan.pola)
    assert service.zapisz(s, plan, lambda: True) == "Zaktualizowano"
    assert json.loads(api.current.dane)["images"] == json.loads(base.dane)["images"]
    assert api.uploads == 0


def test_podglad_wizualny_uzywa_obecnych_i_nowych_danych(aktualizacja):
    plan = plan_for(aktualizacja, frozenset({"name"}))
    assert plan.podglad(False).tytul == "Stary tytul motocykla"
    assert plan.podglad(True).tytul == plan.oferta.tytul
    assert plan.podglad(True).zdjecia == plan.podglad(False).zdjecia
    assert plan.podglad(True).sekcje == plan.podglad(False).sekcje


def test_tryb_opublikowanych_blokuje_szkic_nawet_po_recznym_wpisaniu_id(aktualizacja):
    service, api, _, session, offer, _ = aktualizacja
    api.current = replace(api.current, status="INACTIVE")
    with pytest.raises(BladAllegro, match="nie jest opublikowana"):
        service.przygotuj(
            session,
            offer,
            "123",
            frozenset({"name"}),
            "PLN",
            7,
            lambda: True,
            tylko_opublikowane=True,
        )
    assert api.patches == api.uploads == 0


def test_zaakceptowana_operacja_moze_byc_od_razu_potwierdzona(aktualizacja):
    service, api, _, session, _, _ = aktualizacja
    plan = plan_for(aktualizacja)
    api.pending = True
    api.operacja_szkicu = lambda *args: True
    assert service.zapisz(session, plan, lambda: True) == "Zaktualizowano"
    assert api.patches == 1


def test_oczekiwanie_wyjasnia_czy_operacja_trwa_czy_dane_nie_zgodne(aktualizacja):
    service, api, registry, session, _, _ = aktualizacja
    plan = plan_for(aktualizacja)
    api.pending = True
    service.zapisz(session, plan, lambda: True)
    assert "nadal przetwarza" in service.sprawdz(session, "123", lambda: True, szczegoly=True)
    api.pending = False
    api.current = replace(
        api.current, dane=json_pola({**json.loads(api.current.dane), "name": "Inny"})
    )
    assert "zgodności" in service.sprawdz(session, "123", lambda: True, szczegoly=True)
    assert registry.odczytaj(EdytujOfertyAllegro.klucz(session, "123")) is not None


def test_retry_after_po_patch_jest_oczekiwaniem_a_nie_bledem_zapisu(aktualizacja):
    service, api, _, session, _, _ = aktualizacja
    plan = plan_for(aktualizacja)
    api.pending = True

    def poczekaj(*args):
        raise BladAllegro("PRZETWARZANIE", "Retry-After")

    api.operacja_szkicu = poczekaj
    assert service.zapisz(session, plan, lambda: True) == "Sprawdź wynik"
    assert "Retry-After" in service.sprawdz(session, "123", lambda: True, szczegoly=True)
    assert api.patches == 1


def test_techniczne_metadane_po_zapisie_nie_udaja_bledu_tresci(aktualizacja):
    service, api, _, session, _, _ = aktualizacja
    plan = plan_for(aktualizacja)
    api.pending = True
    service.zapisz(session, plan, lambda: True)
    data = json.loads(api.current.dane)
    data.update(createdAt="nowe", telemetry={"views": 100}, updatedAt="później")
    data["stock"]["sold"] = 100
    data["publication"]["createdAt"] = "później"
    data["productSet"][0]["product"]["name"] = "Metadane katalogu"
    data["productSet"][0]["product"]["images"] = ["https://example.test/catalog.jpg"]
    api.current = replace(api.current, dane=json_pola(data))
    api.pending = False
    assert service.sprawdz(session, "123", lambda: True) == "Zaktualizowano"
    assert api.patches == 1


def test_rendycja_tego_samego_zdjecia_i_format_opisu_potwierdzane_po_restarcie(aktualizacja):
    service, api, registry, session, offer, _ = aktualizacja
    original = "https://a.allegroimg.com/original/abcdef/" + "1" * 26
    scaled = original.replace("/original/", "/s1440/")
    api.wyslij_zdjecie = lambda *args: original
    plan = plan_for(aktualizacja, frozenset({"name", "description", "images"}))
    api.pending = True
    service.zapisz(session, plan, lambda: True)
    data = json.loads(api.current.dane)
    data["images"] = [{"url": scaled, "metadata": {"width": 1440}}]
    for section in data["description"]["sections"]:
        section["metadata"] = {}
        for item in section["items"]:
            if item["type"] == "IMAGE":
                item["url"] = scaled
            else:
                item["content"] += "\r\n"
    api.current = replace(api.current, dane=json_pola(data))
    api.pending = False
    restored = AktualizujPaczkeAllegro(
        api, service.dopasowanie, RejestrZapisowJSON(registry.katalog), service.czas
    )
    assert restored.sprawdz(session, "123", lambda: True) == "Zaktualizowano"
    assert api.patches == 1
    assert offer.tytul not in "".join(p.read_text() for p in registry.katalog.glob("*.json"))


@pytest.mark.parametrize(
    "field,label",
    [
        ("name", "Tytuł"),
        ("images", "Zdjęcia"),
        ("description", "Opis"),
        ("stock", "Ilość"),
        ("sellingMode", "Cena"),
        ("productSet", "productSet"),
        ("publication", "publication"),
    ],
)
def test_roznica_pola_blokuje_potwierdzenie_i_wskazuje_nazwe(aktualizacja, field, label):
    service, api, registry, session, _, _ = aktualizacja
    api.pending = True
    service.zapisz(session, plan_for(aktualizacja), lambda: True)
    data = json.loads(api.current.dane)
    data[field] = None
    api.current = replace(api.current, dane=json_pola(data))
    api.pending = False
    result = service.sprawdz(session, "123", lambda: True, szczegoly=True)
    assert result.startswith("Sprawdź wynik") and label in result
    assert registry.odczytaj(EdytujOfertyAllegro.klucz(session, "123")) is not None
    assert api.patches == 1


def test_stary_rejestr_nie_jest_cicho_potwierdzany_nowa_metoda(aktualizacja):
    from vexlab.przypadki_uzycia.zapis_szkicu_allegro import ProbaZapisu

    service, api, registry, session, _, _ = aktualizacja
    key = EdytujOfertyAllegro.klucz(session, "123")
    registry.rozpocznij(key, ProbaZapisu("f" * 64))
    result = service.sprawdz(session, "123", lambda: True, szczegoly=True)
    assert "Starszy rejestr" in result and registry.odczytaj(key) is not None
    assert not api.patches


def test_rejestr_odrzuca_nieprawidlowa_kontrole_pol(aktualizacja):
    service, _, registry, session, _, _ = aktualizacja
    key = EdytujOfertyAllegro.klucz(session, "123")
    registry.katalog.mkdir()
    (registry.katalog / (key + ".json")).write_text(
        json.dumps(
            {
                "cel": "f" * 64,
                "operacja": "",
                "pola": [["name", "zly skrot"]],
            }
        )
    )
    with pytest.raises(BladAllegro, match="rejestru"):
        registry.odczytaj(key)


def test_odmowa_asynchroniczna_nie_jest_ukrywana_jako_nieznany_wynik(aktualizacja):
    service, api, registry, session, _, _ = aktualizacja
    api.pending = True

    def odmowa(*args):
        raise BladAllegro("ODRZUCONO", "description: Allegro odrzuciło opis")

    api.operacja_szkicu = odmowa
    with pytest.raises(BladAllegro, match="odrzuciło opis") as error:
        service.zapisz(session, plan_for(aktualizacja), lambda: True)
    assert error.value.kod == "ODRZUCONO" and api.patches == 1
    assert registry.odczytaj(EdytujOfertyAllegro.klucz(session, "123")) is not None


def test_kolejnosc_zdjec_i_zewnetrzny_host_nie_sa_pomijane_w_potwierdzeniu():
    from vexlab.przypadki_uzycia.weryfikacja_aktualizacji import odciski_pol

    first = "https://a.allegroimg.com/original/abcdef/" + "1" * 26
    second = "https://a.allegroimg.com/original/abcdef/" + "2" * 26
    expected = dict(odciski_pol({"images": [first, second]}))["images"]
    assert dict(odciski_pol({"images": [second, first]}))["images"] != expected
    assert (
        dict(odciski_pol({"images": [first.replace("a.allegroimg.com", "example.test"), second]}))[
            "images"
        ]
        != expected
    )
