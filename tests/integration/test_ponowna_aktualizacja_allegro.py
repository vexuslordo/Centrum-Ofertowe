"""Archiwizacja blokady dopiero po odczycie zakończenia i jawnej zgodzie."""

import json
from dataclasses import replace

import pytest

from tests.integration.test_aktualizacja_paczki_allegro import aktualizacja as aktualizacja
from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.edycja_ofert_allegro import EdytujOfertyAllegro
from vexlab.przypadki_uzycia.ponowna_aktualizacja_allegro import PonownaAktualizacjaAllegro
from vexlab.przypadki_uzycia.zapis_szkicu_allegro import ProbaZapisu


def kontrola(f, *, operacja="old-op"):
    service, api, registry, session, offer, _ = f
    key = EdytujOfertyAllegro.klucz(session, "123")
    registry.rozpocznij(key, ProbaZapisu("f" * 64, operacja))
    resume = PonownaAktualizacjaAllegro(service)
    result = resume.sprawdz(session, offer, "123", frozenset({"name"}), "PLN", 7, lambda: True)
    return resume, result, key


def test_zakonczona_proba_po_zgodzie_daje_nowy_plan_z_archiwum_bez_patch(aktualizacja):
    service, api, registry, session, _, _ = aktualizacja
    resume, control, key = kontrola(aktualizacja)
    assert registry.odczytaj(key) is not None and api.patches == api.uploads == 0
    plan = resume.potwierdz(session, control, True, lambda: True)
    assert registry.odczytaj(key) is None and api.patches == 0
    archive = list((registry.katalog / "archiwum").glob("*.json"))
    assert len(archive) == 1 and json.loads(archive[0].read_text())["operacja"] == "old-op"
    assert service.zapisz(session, plan, lambda: True) == "Zaktualizowano"
    assert api.patches == 1 and json.loads(api.current.dane)["name"] == plan.oferta.tytul


@pytest.mark.parametrize("mode", ["odmowa", "zmiana", "uplyw", "rejestr", "trwa"])
def test_brak_zgody_lub_nieswieze_dane_nie_zwalniaja_blokady(aktualizacja, mode):
    _, api, registry, session, _, _ = aktualizacja
    resume, control, key = kontrola(aktualizacja)
    if mode == "zmiana":
        api.current = replace(
            api.current, dane=json.dumps({**json.loads(api.current.dane), "name": "Inny tytuł"})
        )
    if mode == "uplyw":
        control = replace(control, czas=control.czas - 121)
    if mode == "rejestr":
        registry.operacja(key, ProbaZapisu("a" * 64, "inna-operacja"))
    if mode == "trwa":
        api.pending = True
    with pytest.raises(BladAllegro):
        resume.potwierdz(session, control, mode != "odmowa", lambda: True)
    assert registry.odczytaj(key) is not None and api.patches == api.uploads == 0
    assert not (registry.katalog / "archiwum").exists()


@pytest.mark.parametrize("operacja", ["", "w-toku"])
def test_bez_potwierdzenia_zakonczenia_nie_ma_nawet_kontroli(aktualizacja, operacja):
    _, api, registry, _, _, _ = aktualizacja
    api.pending = True
    with pytest.raises(BladAllegro):
        kontrola(aktualizacja, operacja=operacja)
    assert not api.patches and not (registry.katalog / "archiwum").exists()


def test_odrzucona_operacja_dopuszcza_kontrole_ale_nie_wysyla_sama(aktualizacja):
    _, api, registry, session, _, _ = aktualizacja

    def odmowa(*args):
        raise BladAllegro("ODRZUCONO", "Allegro odrzuciło poprzedni opis")

    api.operacja_szkicu = odmowa
    resume, control, key = kontrola(aktualizacja)
    assert "odrzucona" in control.powod
    resume.potwierdz(session, control, True, lambda: True)
    assert registry.odczytaj(key) is None and api.patches == 0


def test_awaria_archiwum_nie_usunie_blokady(aktualizacja, monkeypatch):
    from pathlib import Path

    _, api, registry, session, _, _ = aktualizacja
    resume, control, key = kontrola(aktualizacja)

    def awaria(*args):
        raise OSError("Test")

    monkeypatch.setattr(Path, "rename", awaria)
    with pytest.raises(BladAllegro, match="zarchiwizowano"):
        resume.potwierdz(session, control, True, lambda: True)
    assert registry.odczytaj(key) is not None and not api.patches
