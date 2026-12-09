"""Robocze rabaty paczki i osobne ceny kanałów; bez żądań sprzedażowych."""

from dataclasses import replace
from typing import TYPE_CHECKING

from PySide6.QtWidgets import QDialog

from vexlab.gui.rabaty_paczki import KanalRabatu, RabatyPaczki
from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.rabaty_paczki import CenaDoRabatu, RabatPozycji
from vexlab.rdzen.kontrakty import BladTechniczny

if TYPE_CHECKING:
    from vexlab.gui.nowe_szkice_allegro import DialogNowychSzkicow


class RabatyPrzygotowania:
    def __init__(self, dialog: "DialogNowychSzkicow") -> None:
        self.d = dialog
        self.rabaty: dict[str, dict[int, RabatPozycji]] = {"allegro": {}, "presta": {}}

    def dane(self) -> tuple[KanalRabatu, ...]:
        d = self.d
        allegro, presta = [], []
        a_blocked, p_blocked = [], []
        for i, o in enumerate(d.oferty):
            u = d._ustawienia(i)
            allegro.append(CenaDoRabatu(i, o.sku, o.tytul, u.cena or o.cena, u.waluta))
            if not d._edytowalny(i):
                a_blocked.append((i, "Pominięto: istniejący szkic lub niepewny wynik wysyłki."))
            if d.kanaly is not None:
                p = d.kanaly.plany.get(i)
                presta.append(
                    CenaDoRabatu(
                        i,
                        p.sku if p else o.sku,
                        p.tytul if p else o.tytul,
                        p.netto if p else "",
                        p.waluta if p else "",
                        6,
                    )
                )
                if i in d.kanaly.wyniki:
                    p_blocked.append((i, "Pominięto: sprawdź istniejący wynik wysyłki PrestaShop."))
                elif p is None or d.kanaly.konfiguracja is None:
                    p_blocked.append((i, "Najpierw uzupełnij ustawienia oferty PrestaShop."))
        result = [
            KanalRabatu(
                "allegro",
                "Allegro • cena brutto",
                tuple(allegro),
                tuple(a_blocked),
                tuple(self.rabaty["allegro"].values()),
                konto=d.sesja.konto.login,
                srodowisko=d.sesja.srodowisko.value,
            )
        ]
        if d.kanaly is not None:
            result.append(
                KanalRabatu(
                    "presta",
                    "PrestaShop • cena netto",
                    tuple(presta),
                    tuple(p_blocked),
                    tuple(self.rabaty["presta"].values()),
                    konto=d.kanaly.konfiguracja.adres if d.kanaly.konfiguracja else "",
                    srodowisko="Sklep #" + d.kanaly.konfiguracja.sklep
                    if d.kanaly.konfiguracja
                    else "",
                    rodzaj_ceny="netto",
                )
            )
        return tuple(result)

    def rabat_allegro(self, row: int) -> RabatPozycji | None:
        if not 0 <= row < len(self.d.oferty):
            return None
        o, u = self.d.oferty[row], self.d._ustawienia(row)
        r = self.rabaty["allegro"].get(row)
        return (
            r
            if r and r.pasuje(CenaDoRabatu(row, o.sku, o.tytul, u.cena or o.cena, u.waluta))
            else None
        )

    def otworz(self, row: int | None = None) -> None:
        d = self.d
        if d.trwa or d.nieaktualny:
            return
        if row is not None and (not 0 <= row < len(d.oferty) or d.tabela.isRowHidden(row)):
            return
        source = self.dane()
        selected = d.wybrane()
        scopes = [(f"Cała paczka • Produkty: {len(d.oferty)}", tuple(range(len(d.oferty))))]
        default = 0
        if selected:
            scopes.append((f"Zaznaczone produkty ({len(selected)})", selected))
            default = 1
        current = row if row is not None else d.tabela.currentRow()
        if current not in selected and row is None and selected:
            current = selected[0]
        if 0 <= current < len(d.oferty) and not d.tabela.isRowHidden(current):
            scopes.append(("Tylko produkt: " + d.oferty[current].sku, (current,)))
            if row is not None or len(selected) == 1:
                default = len(scopes) - 1
        if not d.oferty:
            return
        dialog = RabatyPaczki(
            d,
            source,
            tuple(scopes),
            default,
            eksport=d.raport_rabatow,
            uruchom=d.uruchom,
        )
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        if not accepted or not dialog.wynik or d.trwa or d.nieaktualny:
            return
        channel = dialog.wybrany_kanal
        before = next((k for k in source if k.klucz == channel), None)
        after = next((k for k in self.dane() if k.klucz == channel), None)
        if before is None or before != after:
            d.info.setText("Dane lub wyniki zmieniły się. Otwórz rabat ponownie.")
            d.info.show()
            return
        changes = dialog.wynik
        eligible = {p.wiersz for p in before.pozycje} - {i for i, _ in before.pominiete}
        if not {r.wiersz for r in changes}.issubset(eligible):
            return
        if channel == "allegro":
            updates = {r.wiersz: replace(d._ustawienia(r.wiersz), cena=r.cena) for r in changes}
            d.ustawienia.update(updates)
            self.rabaty[channel].update((r.wiersz, r) for r in changes)
            d._uniewaznij_wiersze(tuple(updates))
        elif channel == "presta" and d.kanaly is not None:
            k = d.kanaly
            try:
                if k.czytaj().sprawdz() != k.konfiguracja:
                    raise BladAllegro(
                        "RABAT", "Konto sklepu zmieniło się. Otwórz ustawienia ponownie."
                    )
                plans = {r.wiersz: replace(k.plany[r.wiersz], netto=r.cena) for r in changes}
                for plan in plans.values():
                    plan.sprawdz()
            except BladTechniczny as exc:
                d.info.setText(str(exc))
                d.info.show()
                return
            k.plany.update(plans)
            k.robocze.update(plans)
            self.rabaty[channel].update((r.wiersz, r) for r in changes)
            k.pokaz()
            d._przyciski()
        else:
            return
        d._potwierdz_ustawienia(
            f"✓ Rabat {dialog.procent.value():g}% zastosowany • Produkty: {len(changes)} • "
            f"Kanał: {before.nazwa}. Ceny zmieniono w paczce. Oferty nie zostały wysłane."
        )
