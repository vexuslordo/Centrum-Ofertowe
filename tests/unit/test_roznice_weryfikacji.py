from copy import deepcopy

import pytest

from vexlab.przypadki_uzycia.format_odczytu_szkicu import roznica_opisu, zgodny_format_opisu
from vexlab.przypadki_uzycia.roznice_weryfikacji import WeryfikacjaProduktu, podglad_wartosci


def opis(text):
    return {"sections": [{"items": [{"type": "TEXT", "content": text}]}]}


def test_podglad_jest_ograniczony_i_nie_interpretuje_html():
    preview = podglad_wartosci('<img src="file:///test">\n' + "x" * 1000)
    assert len(preview) < 230 and "podgląd skrócony" in preview
    assert "<img" not in preview and r"\u003cimg" in preview and r"\n" in preview
    assert podglad_wartosci(None) != podglad_wartosci("")
    assert not WeryfikacjaProduktu(("różnica",)) and WeryfikacjaProduktu()


def test_maly_podglad_nie_oslabia_pelnego_porownania():
    a, b = opis("x" * 1000 + "A"), opis("x" * 1000 + "B")
    assert not zgodny_format_opisu(a, b)
    detail = roznica_opisu(a, b)
    assert "Sekcja 1, element 1" in detail and "podgląd skrócony" in detail
    assert "wysłano" in detail and "odczytano" in detail
    assert roznica_opisu(opis("abc\r\n"), opis("abc")) == ""


@pytest.mark.parametrize("field", ["sections", "items", "type", "content", "url", "missing"])
def test_roznica_opisu_wskazuje_miejsce_i_rodzaj(field):
    expected = opis("oryginał")
    actual = deepcopy(expected)
    if field == "sections":
        actual["sections"].append({"items": []})
    elif field == "items":
        actual["sections"][0]["items"].append({"type": "TEXT", "content": "Inny"})
    elif field == "type":
        actual["sections"][0]["items"][0]["type"] = "IMAGE"
    elif field == "content":
        actual["sections"][0]["items"][0]["content"] = "inny tekst"
    elif field == "url":
        expected = {
            "sections": [{"items": [{"type": "IMAGE", "url": "https://example.test/1.jpg"}]}]
        }
        actual = deepcopy(expected)
        actual["sections"][0]["items"][0]["url"] = "https://example.test/2.jpg"
    else:
        actual = {}
    result = roznica_opisu(actual, expected)
    assert result and not zgodny_format_opisu(actual, expected)
    if field in {"type", "content", "url"}:
        assert "Sekcja 1, element 1" in result and "wysłano" in result and "odczytano" in result
