"""Sprawy posprzedażowe w zakładce Wiadomości. Dane wyłącznie w RAM."""

from collections.abc import Callable
from datetime import UTC, datetime
from html import escape
from typing import cast

from PySide6.QtCore import QSignalBlocker, Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.prezentacja_spraw import HistoriaSprawy, KartySpraw
from vexlab.gui.prezentacja_wiadomosci import data_wiadomosci, tekst_wiadomosci
from vexlab.gui.producenci import Uruchom
from vexlab.gui.tekst_podgladu import TekstPodgladu
from vexlab.przypadki_uzycia.allegro import SesjaAllegro
from vexlab.przypadki_uzycia.sprawy_allegro import (
    LIMIT_SPRAW,
    MAX_OFFSET_SPRAW,
    OdczytajSprawyAllegro,
    RodzajSprawy,
    SprawaAllegro,
    StronaHistoriiSprawy,
    StronaSpraw,
    WpisSprawy,
)
from vexlab.przypadki_uzycia.terminy_spraw import (
    LicznikiTerminow,
    liczniki_terminow,
    stan_terminu,
    uporzadkuj_sprawy,
)

STATUSY_SPRAW = {
    "DISPUTE_CLOSED": "Dyskusja zamknięta",
    "DISPUTE_ONGOING": "Dyskusja w toku",
    "DISPUTE_UNRESOLVED": "Dyskusja nierozwiązana",
    "CLAIM_SUBMITTED": "Reklamacja zgłoszona",
    "CLAIM_ACCEPTED": "Reklamacja przyjęta",
    "CLAIM_REJECTED": "Reklamacja odrzucona",
    "CREATED": "Zwrot zgłoszony",
    "DISPATCHED": "Przesyłka nadana",
    "IN_TRANSIT": "W transporcie",
    "DELIVERED": "Przesyłka dostarczona",
    "FINISHED": "Zwrot zakończony",
    "FINISHED_APT": "Zakończony przez Allegro Protect",
    "REJECTED": "Zwrot odrzucony",
    "COMMISSION_REFUND_CLAIMED": "Wniosek o zwrot prowizji",
    "COMMISSION_REFUNDED": "Prowizja zwrócona",
    "WAREHOUSE_DELIVERED": "Dostarczono do magazynu Allegro",
    "WAREHOUSE_VERIFICATION": "Weryfikacja w magazynie",
}
ROLE_SPRAW = {
    "BUYER": "Kupujący",
    "SELLER": "Sprzedający",
    "ADMIN": "Allegro",
    "SYSTEM": "System",
    "FULFILLMENT": "Magazyn Allegro",
}


def szczegoly_sprawy(row: SprawaAllegro) -> str:
    lines = [
        row.rodzaj.value + " · " + (row.numer or row.id),
        "Status: " + STATUSY_SPRAW.get(row.status, row.status),
        "Kupujący: " + (row.login or "Brak loginu"),
        "Utworzono / otwarto: " + data_wiadomosci(row.kiedy),
    ]
    if row.zamowienie:
        lines.append("Zamówienie: " + row.zamowienie)
    if row.termin:
        lines.append("Termin decyzji: " + data_wiadomosci(row.termin))
    lines += ["", tekst_wiadomosci(row.temat)]
    if row.opis:
        lines += ["", tekst_wiadomosci(row.opis)]
    for title, values in (
        ("Pozycje zwrotu", row.pozycje),
        ("Przesyłki", row.przesylki),
        ("Oczekiwania kupującego", row.oczekiwania),
        ("Załączniki (bez pobierania)", row.zalaczniki),
    ):
        if values:
            lines += ["", title, *[tekst_wiadomosci(v) for v in values]]
    return "\n".join(lines)


def karta_szczegolow(row: SprawaAllegro) -> str:
    def text(value: str) -> str:
        return escape(tekst_wiadomosci(value)).replace("\n", "<br>")

    sections = [
        "<h2>" + text(row.login or "Kupujący") + "</h2>",
        "<p><b>" + text(STATUSY_SPRAW.get(row.status, row.status)) + "</b></p>",
        "<p>" + text(row.rodzaj.value + " · " + (row.numer or row.id)) + "</p>",
        "<p>Utworzono / otwarto<br><b>" + text(data_wiadomosci(row.kiedy)) + "</b></p>",
    ]
    if row.termin:
        sections.append("<p>Termin decyzji<br><b>" + text(data_wiadomosci(row.termin)) + "</b></p>")
    if row.zamowienie:
        sections.append("<p>Zamówienie<br>" + text(row.zamowienie) + "</p>")
    sections += ["<hr><h3>" + text(row.temat) + "</h3>", "<p>" + text(row.opis) + "</p>"]
    for title, values in (
        ("Pozycje zwrotu", row.pozycje),
        ("Przesyłki", row.przesylki),
        ("Oczekiwania kupującego", row.oczekiwania),
        ("Załączniki (bez pobierania)", row.zalaczniki),
    ):
        if values:
            sections.append(
                "<h3>" + title + "</h3><p>" + "<br>".join(text(v) for v in values) + "</p>"
            )
    return "".join(sections)


class PanelSprawAllegro(QWidget):
    statystyki = Signal(object, int)

    def __init__(
        self,
        uc: OdczytajSprawyAllegro,
        uruchom: Uruchom,
        sesja: Callable[[], SesjaAllegro | None],
        *,
        teraz: Callable[[], datetime] | None = None,
    ) -> None:
        super().__init__()
        self.uc, self.uruchom, self.sesja = uc, uruchom, sesja
        self.teraz = teraz or (lambda: datetime.now(UTC))
        self._czas_podgladu = self.teraz()
        self._sesja = sesja()
        self.rodzaj = RodzajSprawy.ZWROT
        self._nr = self._det_nr = 0
        self.zajete = False
        self._wiecej = False
        self._blad = False
        self._offset = 0
        self._rows: tuple[SprawaAllegro, ...] = ()
        self._wybrana: SprawaAllegro | None = None
        self._wpisy: tuple[WpisSprawy, ...] = ()
        self._historia = 0
        self._wiecej_historii = False
        self._detale_trwaja = False
        self._fraza = ""
        self._odczytano = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.opis = QLabel()
        self.opis.setWordWrap(True)
        layout.addWidget(self.opis)
        filters = QHBoxLayout()
        self.status = QComboBox()
        self.status.setAccessibleName("Status spraw Allegro")
        self.status.addItem("Wszystkie statusy", "")
        self.terminy = QComboBox()
        self.terminy.setAccessibleName("Termin decyzji reklamacji")
        for label, key in (
            ("Wszystkie terminy", ""),
            ("Po terminie", "po_terminie"),
            ("Termin do 24 h", "24h"),
            ("Bez terminu w odczycie", "brak"),
        ):
            self.terminy.addItem(label, key)
        self.sortowanie = QComboBox()
        self.sortowanie.setAccessibleName("Sortowanie spraw")
        self._ustaw_sortowanie()
        for control in (self.status, self.terminy, self.sortowanie):
            filters.addWidget(control)
            control.currentIndexChanged.connect(self._lokalny_filtr)
        layout.addLayout(filters)
        self.licznik = QLabel()
        self.licznik.setWordWrap(True)
        layout.addWidget(self.licznik)
        split = QSplitter()
        left = QWidget()
        lb = QVBoxLayout(left)
        lb.setContentsMargins(0, 0, 0, 0)
        self.lista = QListWidget()
        self.lista.setAccessibleName("Sprawy posprzedażowe Allegro")
        self.lista.setWordWrap(True)
        self.lista.setItemDelegate(KartySpraw(self.lista))
        self.lista.setObjectName("listaRozmow")
        self.lista.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        lb.addWidget(self.lista, 1)
        self.ponow = QPushButton("Ponów wczytywanie")
        self.ponow.hide()
        lb.addWidget(self.ponow)
        self.wiecej = QPushButton("Wczytaj kolejne sprawy")
        self.wiecej.clicked.connect(lambda: self._pobierz(self._offset + LIMIT_SPRAW))
        lb.addWidget(self.wiecej)
        self.ponow.clicked.connect(
            lambda: self._pobierz(self._offset + LIMIT_SPRAW if self._odczytano else 0)
        )
        split.addWidget(left)
        inspector = QFrame()
        inspector.setObjectName("klientWiadomosci")
        ib = QVBoxLayout(inspector)
        heading = QLabel("Szczegóły sprawy")
        ib.addWidget(heading)
        right = QFrame()
        right.setObjectName("rozmowaWiadomosci")
        self.konwersacja = right
        rb = QVBoxLayout(right)
        rb.setContentsMargins(0, 0, 0, 0)
        self.detale = TekstPodgladu("")
        self.detale.setFont(self.font())
        self.detale.setReadOnly(True)
        self.detale.setUndoRedoEnabled(False)
        self.detale.setPlaceholderText("Wybierz sprawę, aby odczytać szczegóły.")
        self.detale.setAccessibleName("Szczegóły sprawy Allegro")
        ib.addWidget(self.detale, 1)
        split.addWidget(inspector)
        self.chat = HistoriaSprawy()
        self.chat.verticalScrollBar().valueChanged.connect(self._scroll_historii)
        self.chat.setAccessibleName("Historia dyskusji lub reklamacji Allegro")
        rb.addWidget(self.chat, 1)
        nav = QHBoxLayout()
        self.odswiez = QPushButton("Odśwież szczegóły")
        self.odswiez.clicked.connect(self.odswiez_wybrana)
        self.wczesniej, self.dalej = (
            QPushButton("← Poprzednie wpisy"),
            QPushButton("Kolejne wpisy →"),
        )
        ib.addWidget(self.odswiez)
        nav.addStretch(1)
        self.wczesniej.hide()
        self.dalej.setText("Wczytaj dalszą historię")
        nav.addWidget(self.dalej)
        self.wczesniej.clicked.connect(
            lambda: self._pobierz_historie(max(0, self._historia - LIMIT_SPRAW))
        )
        self.dalej.clicked.connect(lambda: self._pobierz_historie(self._historia + LIMIT_SPRAW))
        rb.addLayout(nav)
        split.addWidget(right)
        split.setSizes([300, 290, 600])
        layout.addWidget(split, 1)
        self.info = QLabel("Wybierz rodzaj sprawy.")
        self.info.setTextFormat(Qt.TextFormat.PlainText)
        self.info.setWordWrap(True)
        layout.addWidget(self.info)
        self.lista.currentItemChanged.connect(self._wybierz)
        self.lista.verticalScrollBar().valueChanged.connect(self._scroll)
        self.timer_terminow = QTimer(self)
        self.timer_terminow.setInterval(60000)
        self.timer_terminow.timeout.connect(self._odswiez_terminy)
        self.timer_terminow.start()
        self._pokaz()
        self._przyciski()

    @property
    def metryki_terminow(self) -> LicznikiTerminow:
        return liczniki_terminow(self._rows, self._czas_podgladu)

    @property
    def liczba(self) -> int:
        return len(self._rows) if self._odczytano else -1

    def _aktualne(self) -> bool:
        return self._sesja is not None and self.sesja() is self._sesja

    def wyczysc(self, *, zachowaj_filtry: bool = False) -> None:
        self._nr += 1
        self._det_nr += 1
        self.zajete = self._detale_trwaja = False
        self._wiecej = self._blad = self._odczytano = False
        self._rows = ()
        if not zachowaj_filtry:
            self._fraza = ""
            for control in (self.status, self.terminy, self.sortowanie):
                with QSignalBlocker(control):
                    control.setCurrentIndex(0)
            self._statusy(reset=True)
        self._wybrana = None
        self._offset = self._historia = 0
        self._wpisy = ()
        self._wiecej_historii = False
        with QSignalBlocker(self.lista):
            self.lista.clear()
        self.detale.clear()
        self.chat.clear()
        self.info.clear()
        self._pokaz()
        self._przyciski()

    def polaczenie(self) -> None:
        if self.sesja() is not self._sesja:
            self.wyczysc()
            self._sesja = self.sesja()
            self.info.setText("Zmieniono połączenie. Odśwież sprawy bieżącego konta.")

    def otworz(self, rodzaj: RodzajSprawy) -> None:
        self.polaczenie()
        if rodzaj != self.rodzaj:
            self.wyczysc()
            self.rodzaj = rodzaj
        self._ustaw_sortowanie()
        self.terminy.setVisible(rodzaj == RodzajSprawy.REKLAMACJA)
        self.opis.setText(
            rodzaj.value + " · dane z Allegro · wczytywanie przy przewijaniu · odczyt API beta"
        )
        self.konwersacja.setVisible(rodzaj != RodzajSprawy.ZWROT)
        self.chat.setVisible(rodzaj != RodzajSprawy.ZWROT)
        self.wczesniej.hide()
        self.dalej.setVisible(rodzaj != RodzajSprawy.ZWROT)
        if not self._odczytano:
            self._pobierz(0)
        self._przyciski()

    def odswiez_liste(self) -> None:
        if not self.zajete:
            self.wyczysc(zachowaj_filtry=True)
            self._pobierz(0)

    def filtruj(self, fraza: str) -> None:
        self._fraza = fraza.strip().casefold()
        self._pokaz()
        self._przyciski()

    def _pobierz(self, offset: int) -> None:
        session = self._sesja
        if self.zajete or not self._aktualne() or session is None or offset > MAX_OFFSET_SPRAW:
            return
        self._nr += 1
        nr, rodzaj = self._nr, self.rodzaj
        self.zajete, self._blad = True, False
        self.info.setText("Wczytywanie spraw…")
        self._przyciski()

        def ok(value: object) -> None:
            if not self._aktualne() or nr != self._nr or rodzaj != self.rodzaj:
                return
            page = cast(StronaSpraw, value)
            merged = {r.id: r for r in self._rows}
            merged.update((r.id, r) for r in page.pozycje)
            self._rows = tuple(merged.values())
            self._offset, self._wiecej = offset, page.wiecej and offset < MAX_OFFSET_SPRAW
            self.zajete, self._odczytano = False, True
            self._statusy()
            self._pokaz()
            self.info.setText(
                "Wczytano: "
                + str(len(self._rows))
                + (". Przewiń w dół po kolejne sprawy." if self._wiecej else ". Koniec listy.")
            )
            self._przyciski()

        def error(kod: str, text: str) -> None:
            if not self._aktualne() or nr != self._nr:
                return
            self.zajete, self._blad = False, True
            self.info.setText(text)
            self._przyciski()

        self.uruchom(lambda: self.uc.lista(session, rodzaj, offset), ok, error)

    def _ustaw_sortowanie(self) -> None:
        previous = self.sortowanie.currentData() if hasattr(self, "sortowanie") else ""
        with QSignalBlocker(self.sortowanie):
            self.sortowanie.clear()
            self.sortowanie.addItem("Kolejność z Allegro", "allegro")
            self.sortowanie.addItem("Najnowsze sprawy", "najnowsze")
            if self.rodzaj == RodzajSprawy.REKLAMACJA:
                self.sortowanie.addItem("Najbliższy termin decyzji", "termin")
            self.sortowanie.setCurrentIndex(max(0, self.sortowanie.findData(previous)))

    def _statusy(self, *, reset: bool = False) -> None:
        previous = "" if reset else str(self.status.currentData() or "")
        codes = set(r.status for r in self._rows) if not reset else set()
        if previous:
            codes.add(previous)
        with QSignalBlocker(self.status):
            self.status.clear()
            self.status.addItem("Wszystkie statusy", "")
            for code in sorted(codes, key=lambda c: STATUSY_SPRAW.get(c, c)):
                self.status.addItem(STATUSY_SPRAW.get(code, code), code)
            self.status.setCurrentIndex(max(0, self.status.findData(previous)))

    def _lokalny_filtr(self) -> None:
        self._pokaz()
        self._przyciski()

    def _odswiez_terminy(self) -> None:
        if self.isVisible() and self._aktualne() and self.rodzaj == RodzajSprawy.REKLAMACJA:
            self._pokaz()
            self._przyciski()

    def _ukryj_wybrana(self) -> None:
        self._wpisy = ()
        self._det_nr += 1
        self._detale_trwaja = False
        self._wybrana = None
        self._historia = 0
        self._wiecej_historii = False
        self.detale.clear()
        self.chat.clear()

    def _pokaz(self) -> None:
        self._czas_podgladu = self.teraz()
        bar = self.lista.verticalScrollBar()
        value = bar.value()
        visible_ids = set()
        with QSignalBlocker(self.lista), QSignalBlocker(bar):
            self.lista.clear()
            for row in uporzadkuj_sprawy(
                self._rows, str(self.sortowanie.currentData()), self._czas_podgladu
            ):
                text = " ".join(
                    (
                        row.login,
                        row.numer,
                        row.temat,
                        row.status,
                        STATUSY_SPRAW.get(row.status, row.status),
                        row.zamowienie,
                    )
                )
                deadline = stan_terminu(row, self._czas_podgladu)
                if (
                    self._fraza
                    and self._fraza not in tekst_wiadomosci(text).casefold()
                    or self.status.currentData()
                    and row.status != self.status.currentData()
                    or self.rodzaj == RodzajSprawy.REKLAMACJA
                    and self.terminy.currentData()
                    and deadline.klucz != self.terminy.currentData()
                ):
                    continue
                visible_ids.add(row.id)
                label = (row.numer or row.id) + " · " + (row.login or "Brak loginu")
                text_row = (
                    label
                    + "\n"
                    + STATUSY_SPRAW.get(row.status, row.status)
                    + "\n"
                    + tekst_wiadomosci(row.temat)
                )
                if deadline.opis:
                    text_row += (
                        "\n"
                        + deadline.opis
                        + (" • " + data_wiadomosci(row.termin) if deadline.data else "")
                    )
                item = QListWidgetItem(text_row)
                item.setToolTip("<qt>" + escape(text_row).replace("\n", "<br>") + "</qt>")
                item.setData(Qt.ItemDataRole.UserRole, row)
                self.lista.addItem(item)
                if self._wybrana is not None and self._wybrana.id == row.id:
                    self.lista.setCurrentItem(item)
            self.lista.doItemsLayout()
            bar.setValue(value)
        if self._wybrana is not None and self._wybrana.id not in visible_ids:
            self._ukryj_wybrana()
        self.licznik.setText(
            f"Widoczne: {self.lista.count()} • "
            f"Wczytane: {len(self._rows) if self._odczytano else '—'}"
            + (" • Są kolejne sprawy do wczytania" if self._wiecej else "")
        )
        self.wiecej.setVisible(self._wiecej and self.lista.count() < LIMIT_SPRAW)
        self.wiecej.setEnabled(not self.zajete and self._aktualne())

    def _scroll(self, value: int) -> None:
        bar = self.lista.verticalScrollBar()
        if self._wiecej and not self._blad and bar.maximum() > 0 and value >= bar.maximum() - 80:
            self._pobierz(self._offset + LIMIT_SPRAW)

    def _wybierz(self) -> None:
        item = self.lista.currentItem()
        row = item.data(Qt.ItemDataRole.UserRole) if item else None
        if not isinstance(row, SprawaAllegro):
            self._ukryj_wybrana()
            self._przyciski()
            return
        self._det_nr += 1
        self._detale_trwaja = False
        self._historia = 0
        self._wpisy = ()
        self._wiecej_historii = False
        self._wybrana = row
        self.detale.setHtml(karta_szczegolow(row))
        self.chat.clear()
        self.odswiez_wybrana()

    def odswiez_wybrana(self) -> None:
        row, session = self._wybrana, self._sesja
        if row is None or session is None or not self._aktualne() or self._detale_trwaja:
            return
        self._det_nr += 1
        nr = self._det_nr
        self._detale_trwaja = True
        self._przyciski()

        def ok(value: object) -> None:
            if not self._aktualne() or nr != self._det_nr:
                return
            self._detale_trwaja = False
            result = cast(SprawaAllegro, value)
            self._wybrana = result
            self._rows = tuple(result if r.id == result.id else r for r in self._rows)
            self._statusy()
            self._pokaz()
            if self._wybrana is not None:
                self.detale.setHtml(karta_szczegolow(result))
            self._przyciski()
            if self._wybrana is not None and result.rodzaj != RodzajSprawy.ZWROT:
                self._pobierz_historie(0)

        self.uruchom(
            lambda: self.uc.szczegoly(session, row.rodzaj, row.id), ok, self._blad_szczegolow(nr)
        )

    def _blad_szczegolow(self, nr: int) -> Callable[[str, str], None]:
        def error(kod: str, text: str) -> None:
            if self._aktualne() and nr == self._det_nr:
                self._detale_trwaja = False
                self.info.setText(text)
                self._przyciski()

        return error

    def _pobierz_historie(self, offset: int) -> None:
        row, session = self._wybrana, self._sesja
        if (
            row is None
            or row.rodzaj == RodzajSprawy.ZWROT
            or session is None
            or not self._aktualne()
            or self._detale_trwaja
        ):
            return
        self._det_nr += 1
        nr = self._det_nr
        self._detale_trwaja = True
        self._przyciski()

        def ok(value: object) -> None:
            if not self._aktualne() or nr != self._det_nr:
                return
            page = cast(StronaHistoriiSprawy, value)
            self._historia = max(self._historia, offset)
            self._wiecej_historii = page.wiecej
            existing = {e.id: e for e in self._wpisy}
            existing.update({e.id: e for e in page.pozycje})
            # Zachowujemy udokumentowaną kolejność odpowiedzi API; nie zgadujemy
            # sortowania brakujących stron na podstawie dat lokalnych.
            self._wpisy = tuple(existing.values())
            self.chat.ustaw(self._wpisy, ROLE_SPRAW)
            self.info.setText(
                f"Wczytane wpisy: {len(self._wpisy)}"
                + (
                    " · Przewiń w dół, aby wczytać dalszą historię."
                    if page.wiecej
                    else " · Cała dostępna historia."
                )
            )
            self._detale_trwaja = False
            self._przyciski()

        self.uruchom(
            lambda: self.uc.historia(session, row.rodzaj, row.id, offset),
            ok,
            self._blad_szczegolow(nr),
        )

    def _scroll_historii(self, value: int) -> None:
        bar = self.chat.verticalScrollBar()
        if (
            self._wiecej_historii
            and not self._detale_trwaja
            and bar.maximum() > 0
            and value >= bar.maximum() - 60
        ):
            self._pobierz_historie(self._historia + LIMIT_SPRAW)

    def _przyciski(self) -> None:
        self.wiecej.setEnabled(not self.zajete and self._aktualne())
        self.ponow.setVisible(self._blad)
        self.ponow.setEnabled(not self.zajete and self._aktualne())
        self.odswiez.setEnabled(self._wybrana is not None and not self._detale_trwaja)
        self.wczesniej.setEnabled(self._historia > 0 and not self._detale_trwaja)
        self.dalej.setVisible(self._wiecej_historii)
        self.dalej.setEnabled(self._wiecej_historii and not self._detale_trwaja)
        self.statystyki.emit(self.rodzaj, self.liczba)
