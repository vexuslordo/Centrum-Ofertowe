"""Jawny wybór małej rzeczywistej partii; bez odczytów i zapisów Allegro."""

from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QHeaderView,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)

from vexlab.gui.tekst_podgladu import etykieta
from vexlab.gui.ustawienia_ofert_premium import WidokUstawienOfert
from vexlab.przypadki_uzycia.nowe_szkice_allegro import PlanNowegoSzkicu


def wybierz_probe(
    parent: QWidget, plany: tuple[PlanNowegoSzkicu, ...], gotowe: tuple[int, ...]
) -> tuple[int, ...] | None:
    if not gotowe:
        return None
    dialog = QDialog(parent)
    dialog.setObjectName("probaWysylkiAllegro")
    dialog.setWindowTitle("Mała partia — rzeczywiste szkice Allegro")
    view = WidokUstawienOfert(
        dialog,
        "Najpierw wyślij małą partię",
        "To rzeczywiste utworzenie szkiców INACTIVE na koncie Allegro. "
        "Wysyłkę zatwierdzisz osobno. Pozostałe oferty zaczekają na Twoją decyzję.",
        f"{len(gotowe)} gotowych w zakresie",
        panel_boczny=False,
    )
    box = view.sekcja("Pierwsze gotowe pozycje z wybranego zakresu")
    liczba = QSpinBox()
    liczba.setObjectName("liczbaProbyAllegro")
    liczba.setAccessibleName("Liczba szkiców w małej partii")
    liczba.setRange(1, min(10, len(gotowe)))
    liczba.setValue(min(3, len(gotowe)))
    count_row = QHBoxLayout()
    count_row.addWidget(etykieta("Liczba szkiców w małej partii"), 1)
    liczba.setMaximumWidth(110)
    count_row.addWidget(liczba)
    box.addLayout(count_row)
    table = QTableWidget(0, 3)
    table.setObjectName("pozycjeProbyAllegro")
    table.setHorizontalHeaderLabels(("SKU / sygnatura", "Produkt", "Kategoria"))
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    table.verticalHeader().hide()
    box.addWidget(table)

    def odswiez() -> None:
        rows = gotowe[: liczba.value()]
        table.setRowCount(len(rows))
        for row, i in enumerate(rows):
            plan = plany[i]
            for col, value in enumerate(
                (plan.oferta.sku, plan.oferta.tytul, plan.produkt.kategoria if plan.produkt else "")
            ):
                item = QTableWidgetItem(value)
                item.setToolTip(value)
                table.setItem(row, col, item)

    liczba.valueChanged.connect(odswiez)
    odswiez()
    buttons = QDialogButtonBox(
        QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
    )
    buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Przejdź do potwierdzenia…")
    buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Anuluj")
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    view.stopka(buttons)
    buttons.button(QDialogButtonBox.StandardButton.Cancel).setDefault(True)
    result = gotowe[: liczba.value()] if dialog.exec() == QDialog.DialogCode.Accepted else None
    dialog.deleteLater()
    return result
