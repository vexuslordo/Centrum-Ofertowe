"""Czytelny wybór jednej grupy parametrów; bez zmian danych i żądań Allegro."""

from dataclasses import dataclass

from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QDialogButtonBox,
    QHeaderView,
    QPlainTextEdit,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)

from vexlab.gui.ustawienia_ofert_premium import WidokUstawienOfert


@dataclass(frozen=True)
class GrupaParametrowPaczki:
    kategoria: str
    nazwa: str
    nowy: bool
    pozycje: tuple[tuple[str, str], ...]
    gotowe: int


def wybierz_grupe(parent: QWidget, grupy: tuple[GrupaParametrowPaczki, ...]) -> int | None:
    if not grupy:
        return None
    dialog = QDialog(parent)
    dialog.setObjectName("grupyParametrowPaczki")
    dialog.setWindowTitle("Parametry według kategorii Allegro")
    view = WidokUstawienOfert(
        dialog,
        "Wybierz grupę parametrów",
        "Ustawienia zastosujesz tylko do produktów tej kategorii i tego trybu katalogowego. "
        "Pozostałe grupy zachowają własne wartości.",
        f"{len(grupy)} grup",
        panel_boczny=False,
    )
    box = view.sekcja("Kategorie produktów w wybranym zakresie")
    table = QTableWidget(len(grupy), 5)
    table.setObjectName("listaGrupParametrow")
    table.setHorizontalHeaderLabels(("Kategoria", "Nazwa", "Tryb", "Pozycje", "Gotowe w planie"))
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    table.verticalHeader().hide()
    for row, group in enumerate(grupy):
        for col, value in enumerate(
            (
                group.kategoria,
                group.nazwa,
                "Nowe produkty" if group.nowy else "Katalog Allegro",
                str(len(group.pozycje)),
                f"{group.gotowe}/{len(group.pozycje)}",
            )
        ):
            item = QTableWidgetItem(value)
            item.setToolTip(value)
            table.setItem(row, col, item)
    box.addWidget(table)
    details = QPlainTextEdit()
    details.setReadOnly(True)
    details.setAccessibleName("Produkty wybranej grupy parametrów")
    details.setMaximumHeight(130)
    box.addWidget(details)

    def pokaz() -> None:
        row = table.currentRow()
        details.setPlainText(
            "\n".join(f"{sku} • {title}" for sku, title in grupy[row].pozycje)
            if 0 <= row < len(grupy)
            else ""
        )

    table.currentCellChanged.connect(pokaz)
    table.setCurrentCell(0, 0)
    buttons = QDialogButtonBox(
        QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
    )
    buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Uzupełnij tę grupę…")
    buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Anuluj")
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    view.stopka(buttons)
    buttons.button(QDialogButtonBox.StandardButton.Cancel).setDefault(True)
    result = table.currentRow() if dialog.exec() == QDialog.DialogCode.Accepted else None
    dialog.deleteLater()
    return result
