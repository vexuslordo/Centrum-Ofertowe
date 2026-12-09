"""Załączniki producenta; nie są oceną zgodności ani PodmiotemGPSR."""

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol
from uuid import UUID

from vexlab.przypadki_uzycia.producenci import RepozytoriumProducentow
from vexlab.rdzen.kontrakty import BladTechniczny

MAX_PLIK = 10 * 1024 * 1024
MAX_PRODUCENT = 100 * 1024 * 1024
MAX_BIBLIOTEKA = 512 * 1024 * 1024
TYPY = ("Instrukcja", "Informacje bezpieczeństwa", "Deklaracja", "Inny dokument")


@dataclass(frozen=True)
class PlikGPSR:
    nazwa: str
    format: str
    dane: bytes = field(repr=False)

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.dane).hexdigest()


@dataclass(frozen=True)
class DokumentGPSR:
    id: UUID
    producent: UUID
    nazwa: str
    typ: str
    plik: str
    format: str
    rozmiar: int
    sha256: str
    dodano_utc: str
    aktywny: bool = True


@dataclass(frozen=True)
class PlanImportuGPSR:
    producent: UUID
    zrodlo: UUID | None
    dokumenty: tuple[tuple[DokumentGPSR, bytes], ...] = field(repr=False)


class PlikiGPSR(Protocol):
    def zapisz(self, path: Path, dane: bytes) -> None: ...
    def czytaj(self, path: Path) -> PlikGPSR: ...
    def czytaj_archiwum(self, path: Path) -> tuple[tuple[DokumentGPSR, bytes], ...]: ...
    def eksportuj(self, path: Path, dokumenty: tuple[tuple[DokumentGPSR, bytes], ...]) -> None: ...


class BibliotekaGPSR(Protocol):
    def importuj(
        self, producent: UUID, dokumenty: tuple[tuple[DokumentGPSR, bytes], ...]
    ) -> int: ...
    def lista(self, producent: UUID, archiwum: bool) -> tuple[DokumentGPSR, ...]: ...
    def dodaj(self, producent: UUID, nazwa: str, typ: str, plik: PlikGPSR) -> DokumentGPSR: ...
    def pobierz(self, producent: UUID, ident: UUID) -> tuple[DokumentGPSR, bytes]: ...
    def aktywnosc(self, producent: UUID, ident: UUID, aktywny: bool) -> None: ...
    def liczby(self) -> dict[UUID, int]: ...


class DokumentyProducenta:
    def __init__(
        self, producenci: RepozytoriumProducentow, biblioteka: BibliotekaGPSR, pliki: PlikiGPSR
    ):
        self.producenci, self.biblioteka, self.pliki = producenci, biblioteka, pliki

    def _producent(self, ident: UUID) -> None:
        if self.producenci.pobierz_producenta(ident) is None:
            raise BladTechniczny("Producent nie istnieje. Odśwież rejestr.")

    def lista(self, producent: UUID, archiwum: bool = False) -> tuple[DokumentGPSR, ...]:
        self._producent(producent)
        return self.biblioteka.lista(producent, archiwum)

    def dodaj(self, producent: UUID, path: Path, nazwa: str, typ: str) -> DokumentGPSR:
        self._producent(producent)
        nazwa = nazwa.strip()
        if not 1 <= len(nazwa) <= 200 or any(ord(c) < 32 for c in nazwa) or typ not in TYPY:
            raise BladTechniczny("Podaj nazwę dokumentu (1–200 znaków) i wybierz rodzaj.")
        return self.biblioteka.dodaj(producent, nazwa, typ, self.pliki.czytaj(path))

    def pobierz(self, producent: UUID, ident: UUID) -> tuple[DokumentGPSR, bytes]:
        self._producent(producent)
        doc, dane = self.biblioteka.pobierz(producent, ident)
        if len(dane) != doc.rozmiar or hashlib.sha256(dane).hexdigest() != doc.sha256:
            raise BladTechniczny("Suma dokumentu jest nieprawidłowa. Zachowaj kopię biblioteki.")
        return doc, dane

    def aktywnosc(self, producent: UUID, ident: UUID, aktywny: bool) -> None:
        self._producent(producent)
        self.biblioteka.aktywnosc(producent, ident, aktywny)

    def liczby(self) -> dict[UUID, int]:
        return self.biblioteka.liczby()

    def eksportuj(self, producent: UUID, path: Path) -> None:
        docs = self.lista(producent, True)
        self.pliki.eksportuj(path, tuple(self.pobierz(producent, d.id) for d in docs))

    def przygotuj_import(self, producent: UUID, path: Path) -> PlanImportuGPSR:
        self._producent(producent)
        docs = self.pliki.czytaj_archiwum(path)
        return PlanImportuGPSR(producent, docs[0][0].producent if docs else None, docs)

    def importuj(self, plan: PlanImportuGPSR) -> int:
        self._producent(plan.producent)
        return self.biblioteka.importuj(plan.producent, plan.dokumenty)

    def zapisz_plik(self, producent: UUID, ident: UUID, path: Path) -> None:
        _, dane = self.pobierz(producent, ident)
        self.pliki.zapisz(path, dane)
