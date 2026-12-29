"""Przegląd odczytanych podpowiedzi kategorii, bez zapisu Allegro."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QDialogButtonBox,
    QHeaderView,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)

from vexlab.gui.ustawienia_ofert_premium import WidokUstawienOfert
from vexlab.przypadki_uzycia.kategorie_paczki_allegro import DoborKategorii
from vexlab.przypadki_uzycia.paczki_ofert import OfertaPodglad


def sprawdz_propozycje(
    parent: QWidget, oferty: tuple[OfertaPodglad, ...], wyniki: tuple[DoborKategorii, ...]
) -> frozenset[int] | None:
    dialog = QDialog(parent)
    dialog.setWindowTitle("Sprawdź propozycje kategorii Allegro")
    view = WidokUstawienOfert(
        dialog,
        "Propozycje kategorii dla każdej pozycji",
        "Sprawdź produkt i propozycję Allegro. Odznaczone nowe pozycje będą wymagać "
        "ręcznego wyboru kategorii. Anulowanie zachowa dotychczasowe ustawienia.",
        f"{len(wyniki)} pozycji",
        panel_boczny=False,
    )
    box = view.sekcja("Produkt → propozycja Allegro")
    table = QTableWidget(len(wyniki), 3)
    table.setObjectName("propozycjeKategoriiPaczki")
    table.setHorizontalHeaderLabels(("Wybór / SKU", "Produkt", "Propozycja Allegro"))
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    table.verticalHeader().hide()
    table.verticalHeader().setDefaultSectionSize(64)
    for row, (oferta, wynik) in enumerate(zip(oferty, wyniki, strict=True)):
        item = QTableWidgetItem(oferta.sku)
        if wynik.produkt is not None:
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked)
        table.setItem(row, 0, item)
        table.setItem(row, 1, QTableWidgetItem(oferta.tytul))
        label = (
            wynik.nazwa + " · " + wynik.ustawienia.kategoria if wynik.produkt else wynik.komunikat
        )
        category = QTableWidgetItem(label)
        category.setToolTip(label)
        table.setItem(row, 2, category)
    box.addWidget(table)
    buttons = QDialogButtonBox(
        QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
    )
    buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Zastosuj propozycje")
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    view.stopka(buttons)
    buttons.button(QDialogButtonBox.StandardButton.Cancel).setDefault(True)
    if dialog.exec() != QDialog.DialogCode.Accepted:
        return None
    return frozenset(
        i
        for i in range(len(wyniki))
        if (choice := table.item(i, 0)) is not None and choice.checkState() == Qt.CheckState.Checked
    )
