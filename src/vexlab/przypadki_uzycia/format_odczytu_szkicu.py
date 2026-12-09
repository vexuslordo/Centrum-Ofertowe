"""Porównanie formatu odczytu, bez pomijania treści opisu i adresów zdjęć."""


def _element(actual: object, expected: object) -> bool:
    if not isinstance(actual, dict) or not isinstance(expected, dict):
        return False
    if actual.get("type") != expected.get("type"):
        return False
    if expected.get("type") == "IMAGE":
        return actual.get("url") == expected.get("url")
    if expected.get("type") != "TEXT":
        return False
    text, wanted = actual.get("content"), expected.get("content")
    return (
        isinstance(text, str)
        and isinstance(wanted, str)
        and text.replace("\r\n", "\n").strip() == wanted.replace("\r\n", "\n").strip()
    )


def _sekcja(actual: object, expected: object) -> bool:
    if not isinstance(actual, dict) or not isinstance(expected, dict):
        return False
    items, wanted = actual.get("items"), expected.get("items")
    return (
        isinstance(items, list)
        and isinstance(wanted, list)
        and len(items) == len(wanted)
        and all(_element(a, e) for a, e in zip(items, wanted, strict=True))
    )


def zgodny_format_opisu(actual: object, expected: object) -> bool:
    if not isinstance(actual, dict) or not isinstance(expected, dict):
        return False
    sections, wanted = actual.get("sections"), expected.get("sections")
    return (
        isinstance(sections, list)
        and isinstance(wanted, list)
        and len(sections) == len(wanted)
        and all(_sekcja(a, e) for a, e in zip(sections, wanted, strict=True))
    )


def roznica_opisu(actual: object, expected: object) -> str:
    """Pierwsza różnica; nie służy do potwierdzania zgodności lub tworzenia odcisku."""
    from vexlab.przypadki_uzycia.roznice_weryfikacji import porownanie

    if zgodny_format_opisu(actual, expected):
        return ""
    if not isinstance(actual, dict) or not isinstance(actual.get("sections"), list):
        return "brak prawidłowej listy sekcji w odczycie"
    if not isinstance(expected, dict) or not isinstance(expected.get("sections"), list):
        return "brak prawidłowego opisu odniesienia"
    sections, wanted = actual["sections"], expected["sections"]
    if len(sections) != len(wanted):
        return porownanie("Liczba sekcji", len(wanted), len(sections))
    for i, (section, target) in enumerate(zip(sections, wanted, strict=True), 1):
        if not isinstance(section, dict) or not isinstance(target, dict):
            return f"Sekcja {i}: brak prawidłowej struktury"
        items, expected_items = section.get("items"), target.get("items")
        if not isinstance(items, list) or not isinstance(expected_items, list):
            return f"Sekcja {i}: brak prawidłowej listy elementów"
        if len(items) != len(expected_items):
            return porownanie(f"Sekcja {i}, liczba elementów", len(expected_items), len(items))
        for j, (item, expected_item) in enumerate(zip(items, expected_items, strict=True), 1):
            if _element(item, expected_item):
                continue
            label = f"Sekcja {i}, element {j}"
            if not isinstance(item, dict) or not isinstance(expected_item, dict):
                return label + ": brak prawidłowej struktury"
            if item.get("type") != expected_item.get("type"):
                return porownanie(label + ", typ", expected_item.get("type"), item.get("type"))
            if expected_item.get("type") not in {"TEXT", "IMAGE"}:
                return label + ": nieobsługiwany typ elementu"
            key = "url" if expected_item.get("type") == "IMAGE" else "content"
            return porownanie(
                label + (", adres zdjęcia" if key == "url" else ", tekst"),
                expected_item.get(key),
                item.get(key),
            )
    return "niepotwierdzony format opisu"
