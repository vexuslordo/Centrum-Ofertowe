"""Niezmienny podgląd istniejącego zakresu i planów, bez API i zmian wysyłki."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QPlainTextEdit,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.tekst_podgladu import etykieta
from vexlab.przypadki_uzycia.rabaty_paczki import CenaDoRabatu

if TYPE_CHECKING:
    from vexlab.gui.nowe_szkice_allegro import DialogNowychSzkicow


@dataclass(frozen=True)
class PozycjaPodgladuWysylki:
    pozycja: int
    kanal: str
    konto: str
    srodowisko: str
    sku: str
    tytul: str
    cena: str
    rodzaj_ceny: str
    waluta: str
    ilosc: str
    rabat: str
    objeta: bool
    stan: str
    uwagi: str


def podglad_planow(d: "DialogNowychSzkicow") -> tuple[PozycjaPodgladuWysylki, ...]:
    """Korzysta z tych samych metod kwalifikacji co istniejący przycisk wysyłki."""
    rows = d.wybrane() or tuple(i for i in range(len(d.oferty)) if not d.tabela.isRowHidden(i))
    k = d.kanaly
    allegro = k is None or k.allegro.isChecked()
    presta = k is not None and k.presta.isChecked()
    a_ready, p_ready = k.gotowe() if k else (tuple(i for i in rows if d._mozna_wyslac(i)), ())
    brak_producenta = bool(
        d.katalog_uzytkownika is not None
        and d.zapis_lokalny.isChecked()
        and not d.producent_lokalny.currentText().strip()
    )
    result = []
    for i in rows:
        o = d.oferty[i]
        if allegro:
            p = d.plany[i] if i < len(d.plany) else None
            w = d.wyniki[i] if i < len(d.wyniki) else None
            ready = i in a_ready and not brak_producenta
            details = list(p.bledy if p else ("Najpierw przygotuj paczkę do wysyłki.",))
            if brak_producenta:
                details.append(
                    "Zapis lokalny włączony: wybierz producenta lokalnego przed wysyłką."
                )
            if w and not ready:
                details.append(
                    w.stan + ": " + w.komunikat + (" • ID: " + w.ident if w.ident else "")
                )
            if d.duplikaty.get(i):
                details.append("Znaleziono istniejącą ofertę Allegro; pozycja będzie pominięta.")
            if not ready and not details:
                details.append("Pozycja nie jest gotowa w bieżącym zakresie.")
            if p is not None:
                images = set(p.oferta.zdjecia) | {
                    e.adres for section in p.oferta.sekcje for e in section if e.typ == "obraz"
                }
                details.extend(
                    (
                        "\nDane przygotowanego planu:",
                        "SKU / sygnatura: " + p.oferta.sku,
                        "EAN: "
                        + (
                            "pominięty na życzenie"
                            if p.ustawienia.pomin_ean
                            else p.oferta.ean or "brak w paczce"
                        ),
                        "Kategoria Allegro: " + (p.produkt.kategoria if p.produkt else "do wyboru"),
                        "Produkt katalogowy: "
                        + (
                            p.produkt.id
                            if p.produkt and not p.ustawienia.nowy
                            else "nowa definicja"
                            if p.ustawienia.nowy
                            else "do wyboru"
                        ),
                        f"Zdjęcia w planie: {len(images)}",
                        "Walidacja bieżącego planu: "
                        + (
                            "sprawdź wymienione powyżej błędy"
                            if p.bledy
                            else "walidacja szkicu bez błędów"
                        ),
                        (
                            "Tryb kontroli: komplet danych do publikacji"
                            if p.ustawienia.gotowosc
                            else "Tryb kontroli: szkic. Pełną kontrolę GPSR "
                            "i parametrów publikacji "
                            "włącz opcją Przygotuj komplet danych do publikacji."
                        ),
                        "Ostateczną weryfikację wykonuje Allegro. "
                        "Gotowy szkic nie oznacza publikacji.",
                    )
                )
            r = d.rabaty.rabat_allegro(i) if p else None
            if (
                r is not None
                and p is not None
                and not r.pasuje(
                    CenaDoRabatu(
                        i,
                        p.oferta.sku,
                        p.oferta.tytul,
                        p.ustawienia.cena or p.oferta.cena,
                        p.ustawienia.waluta,
                    )
                )
            ):
                r = None
            result.append(
                PozycjaPodgladuWysylki(
                    i + 1,
                    "Allegro",
                    d.sesja.konto.login,
                    d.sesja.srodowisko.value,
                    p.oferta.sku if p else o.sku,
                    p.oferta.tytul if p else o.tytul,
                    (p.ustawienia.cena or p.oferta.cena) if p else "",
                    "brutto",
                    p.ustawienia.waluta if p else "",
                    str(p.ustawienia.ilosc) if p else "",
                    r.procent + "%" if r else "",
                    ready,
                    "Do wysłania" if ready else "Pominięto",
                    "\n".join(details),
                )
            )
        if presta and k is not None:
            plan = k.plany.get(i)
            previous = k.wyniki.get(i)
            ready_p = i in p_ready and k.konfiguracja is not None
            discount = k.d.rabaty.rabaty["presta"].get(i)
            if discount is not None and (
                plan is None
                or not discount.pasuje(
                    CenaDoRabatu(
                        i,
                        plan.sku,
                        plan.tytul,
                        plan.netto,
                        plan.waluta,
                        6,
                    )
                )
            ):
                discount = None
            note = (
                previous.stan
                + ": "
                + previous.powod
                + (" • ID: " + previous.ident if previous.ident else "")
                if previous
                else ""
            )
            if not plan or k.konfiguracja is None:
                note = "Najpierw przygotuj ustawienia oferty PrestaShop. " + note
            elif previous and ready_p:
                note = "Obsługa istniejącego wyniku przez rejestr PrestaShop. " + note
            result.append(
                PozycjaPodgladuWysylki(
                    i + 1,
                    "PrestaShop",
                    k.konfiguracja.adres if k.konfiguracja else "",
                    "Sklep #" + k.konfiguracja.sklep if k.konfiguracja else "",
                    plan.sku if plan else o.sku,
                    plan.tytul if plan else o.tytul,
                    plan.netto if plan else "",
                    "netto",
                    plan.waluta if plan else "",
                    str(plan.ilosc) if plan else "",
                    discount.procent + "%" if discount else "",
                    ready_p,
                    "Obsługa wyniku"
                    if previous and ready_p
                    else "Do wysłania"
                    if ready_p
                    else "Pominięto",
                    note,
                )
            )
    return tuple(result)


class PodgladWysylki(QDialog):
    def __init__(self, parent: QWidget, pozycje: tuple[PozycjaPodgladuWysylki, ...]) -> None:
        super().__init__(parent)
        self.pozycje = pozycje
        self.setWindowTitle("Kontrola przed wysyłką • braki, dane i zakres")
        self.resize(1120, 660)
        layout = QVBoxLayout(self)
        summary = []
        for name in dict.fromkeys(p.kanal for p in pozycje):
            group = [p for p in pozycje if p.kanal == name]
            summary.append(f"{name}: do obsługi {sum(p.objeta for p in group)} / {len(group)}")
        layout.addWidget(etykieta(" • ".join(summary) or "Brak pozycji w wybranym zakresie."))
        layout.addWidget(
            etykieta(
                "Podgląd z chwili otwarcia. Ceny po rabacie pochodzą z przygotowanych planów. "
                "Allegro: szkice INACTIVE • PrestaShop: produkty nieaktywne (active=0)."
            )
        )
        controls = QHBoxLayout()
        self.szukaj = QLineEdit()
        self.szukaj.setPlaceholderText("Szukaj SKU, produktu, konta lub powodu…")
        self.szukaj.setAccessibleName("Wyszukaj w podglądzie wysyłki")
        self.filtr = QComboBox()
        self.filtr.addItems(("Wszystkie pozycje", "Objęte operacją", "Pominięte"))
        controls.addWidget(self.szukaj, 1)
        controls.addWidget(self.filtr)
        layout.addLayout(controls)
        self.tabela = QTableWidget(len(pozycje), 13)
        self.tabela.setHorizontalHeaderLabels(
            (
                "SKU",
                "Produkt",
                "Kanał",
                "Cena w planie",
                "Rodzaj ceny",
                "Waluta",
                "Ilość",
                "Rabat",
                "Obsługa",
                "Pozycja",
                "Konto / sklep",
                "Środowisko",
                "Powód / uwagi",
            )
        )
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabela.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        for col, width in (
            (0, 130),
            (1, 260),
            (2, 100),
            (3, 120),
            (4, 95),
            (5, 65),
            (6, 60),
            (7, 80),
            (8, 130),
        ):
            self.tabela.setColumnWidth(col, width)
        for col in range(9, 13):
            self.tabela.setColumnHidden(col, True)
        for row, p in enumerate(pozycje):
            values = (
                p.sku,
                p.tytul,
                p.kanal,
                p.cena or "—",
                p.rodzaj_ceny,
                p.waluta or "—",
                p.ilosc or "—",
                p.rabat or "—",
                p.stan,
                str(p.pozycja),
                p.konto,
                p.srodowisko,
                p.uwagi,
            )
            for col, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setToolTip(value)
                self.tabela.setItem(row, col, item)
        layout.addWidget(self.tabela, 1)
        self.szczegoly = QPlainTextEdit()
        self.szczegoly.setReadOnly(True)
        self.szczegoly.setAccessibleName("Pełne szczegóły pozycji podglądu wysyłki")
        self.szczegoly.setMinimumHeight(155)
        self.szczegoly.setMaximumHeight(220)
        layout.addWidget(self.szczegoly)
        self.tabela.currentCellChanged.connect(self._szczegoly)
        self.licznik = etykieta("")
        layout.addWidget(self.licznik)
        layout.addWidget(
            etykieta(
                "Podgląd nie wysyła ofert ani nie zmienia cen. Zamknij okno i użyj dotychczasowego "
                "przycisku wysyłki, aby osobno potwierdzić operację. "
                "Nie sumujemy cen brutto, netto i różnych walut."
            )
        )
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText("Zamknij podgląd")
        buttons.button(QDialogButtonBox.StandardButton.Close).setAutoDefault(False)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.szukaj.textChanged.connect(self._filtruj)
        self.filtr.currentIndexChanged.connect(self._filtruj)
        if pozycje:
            self.tabela.setCurrentCell(0, 0)
        self._filtruj()

    def _szczegoly(self, *_args: object) -> None:
        row = self.tabela.currentRow()
        if not 0 <= row < len(self.pozycje) or self.tabela.isRowHidden(row):
            self.szczegoly.clear()
            return
        p = self.pozycje[row]
        self.szczegoly.setPlainText(
            f"Pozycja paczki: {p.pozycja} • {p.kanal} • {p.sku} • {p.stan}\n"
            f"Konto / sklep: {p.konto or '—'} • Środowisko: {p.srodowisko or '—'}\n"
            + (
                p.uwagi
                or "Pozycja objęta planowaną operacją. Wysyłka wymaga osobnego potwierdzenia."
            )
        )

    def _filtruj(self) -> None:
        query = self.szukaj.text().strip().casefold()
        shown = 0
        for row, p in enumerate(self.pozycje):
            matches = (
                self.filtr.currentIndex() == 0
                or (self.filtr.currentIndex() == 1 and p.objeta)
                or (self.filtr.currentIndex() == 2 and not p.objeta)
            ) and query in " ".join((p.sku, p.tytul, p.konto, p.srodowisko, p.uwagi)).casefold()
            self.tabela.setRowHidden(row, not matches)
            shown += matches
        if self.tabela.currentRow() < 0 or self.tabela.isRowHidden(self.tabela.currentRow()):
            self.tabela.clearSelection()
            visible = next(
                (i for i in range(len(self.pozycje)) if not self.tabela.isRowHidden(i)), -1
            )
            self.tabela.setCurrentCell(visible, 0)
        self._szczegoly()
        self.licznik.setText(f"Wyświetlono: {shown} / {len(self.pozycje)} wierszy kanałów.")
