"""Kontrola odczytu i dekodowania galerii przed wysyłką; bez zapisu Allegro."""

from collections.abc import Callable
from dataclasses import replace

from vexlab.przypadki_uzycia.bledy import BladScenariuszaKatalogu
from vexlab.przypadki_uzycia.nowe_szkice_allegro import NoweSzkiceAllegro, PlanNowegoSzkicu
from vexlab.przypadki_uzycia.podglad_zdjec import PodgladZdjec
from vexlab.rdzen.kontrakty import BladTechniczny


class KontrolaZdjecPaczki:
    def __init__(self, obrazy: PodgladZdjec) -> None:
        self.obrazy = obrazy

    def sprawdz(
        self,
        plany: tuple[PlanNowegoSzkicu, ...],
        indeksy: frozenset[int],
        stop: Callable[[], bool],
        postep: Callable[[int, int, str], None],
    ) -> tuple[PlanNowegoSzkicu, ...]:
        cache: dict[str, str] = {}
        result = list(plany)
        done = 0
        for i, p in enumerate(plany):
            if i not in indeksy:
                continue
            errors = []
            for n, url in enumerate(NoweSzkiceAllegro._zdjecia(p.oferta), 1):
                if stop():
                    errors.append("Nie ukończono kontroli zdjęć. Sprawdź paczkę ponownie.")
                    break
                if url not in cache:
                    try:
                        self.obrazy.pobierz(url)
                        cache[url] = ""
                    except (BladScenariuszaKatalogu, BladTechniczny, ValueError, OSError):
                        cache[url] = "Nie można pobrać lub odczytać obrazu. Popraw źródło zdjęcia."
                if cache[url]:
                    errors.append(f"Zdjęcie {n}: {cache[url]}")
            if errors:
                result[i] = replace(p, bledy=tuple(dict.fromkeys((*p.bledy, *errors))))
            done += 1
            postep(done, len(indeksy), p.oferta.sku)
        return tuple(result)
