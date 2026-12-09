"""Biblioteka załączników: wczytanie, podgląd, archiwizacja i eksport."""

from collections.abc import Callable
from html import escape
from pathlib import Path
from typing import cast
from uuid import UUID

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtPdf import QPdfDocument
from PySide6.QtPdfWidgets import QPdfView
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from shiboken6 import isValid

from vexlab.gui.premium import font_danych
from vexlab.gui.producenci import Uruchom
from vexlab.gui.producenci_premium import data_producenta
from vexlab.przypadki_uzycia.dokumenty_gpsr import (
    TYPY,
    DokumentGPSR,
    DokumentyProducenta,
    PlanImportuGPSR,
)
from vexlab.przypadki_uzycia.producenci import ProducentDTO


class PodgladDokumentu(QDialog):
    def __init__(self, parent: QWidget, doc: DokumentGPSR, dane: bytes):
        super().__init__(parent)
        self.setWindowTitle(doc.nazwa)
        self.resize(900, 750)
        box = QVBoxLayout(self)
        if doc.format == "pdf":
            self.pdf = QPdfDocument(self)
            self.buffer = QBuffer(self.pdf)
            self.buffer.setData(QByteArray(dane))
            self.buffer.open(QIODevice.OpenModeFlag.ReadOnly)
            self.pdf.load(self.buffer)
            view = QPdfView(self)
            view.setDocument(self.pdf)
            view.setPageMode(QPdfView.PageMode.MultiPage)
            view.setZoomMode(QPdfView.ZoomMode.FitToWidth)
            box.addWidget(view)
        else:
            image = QLabel()
            image.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pix = QPixmap()
            pix.loadFromData(dane)
            image.setPixmap(
                pix.scaled(
                    1500,
                    1800,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
            scroll = QScrollArea()
            scroll.setWidget(image)
            scroll.setWidgetResizable(True)
            box.addWidget(scroll)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText("Zamknij")
        buttons.rejected.connect(self.reject)
        box.addWidget(buttons)

    def done(self, result: int) -> None:
        if hasattr(self, "pdf"):
            self.pdf.close()
            self.buffer.close()
        super().done(result)


class DialogDokumentow(QDialog):
    def __init__(
        self,
        parent: QWidget,
        producent: ProducentDTO,
        service: DokumentyProducenta,
        uruchom: Uruchom,
        zmieniono: Callable[[], None],
    ):
        super().__init__(parent)
        self.producent, self.service, self.uruchom = producent, service, uruchom
        self._zmieniono = zmieniono
        self.trwa = False
        self.docs: tuple[DokumentGPSR, ...] = ()
        self._selected: UUID | None = None
        self._notice = ""
        self._komunikat = ""
        self.setWindowTitle("Dokumenty GPSR · " + producent.nazwa)
        self.resize(1000, 620)
        box = QVBoxLayout(self)
        title = QLabel(producent.nazwa)
        title.setTextFormat(Qt.TextFormat.PlainText)
        title.setObjectName("marka")
        box.addWidget(title)
        info = QLabel(
            "Lokalne załączniki producenta. Obecność plików nie potwierdza zgodności GPSR. "
            "Kopia katalogu produktów nie zawiera tej biblioteki — użyj Eksportuj archiwum."
        )
        info.setWordWrap(True)
        info.setObjectName("opis")
        box.addWidget(info)
        row = QHBoxLayout()
        self.dodaj = QPushButton("+ Dodaj dokument")
        self.dodaj.setObjectName("primary")
        self.podglad = QPushButton("Podgląd")
        self.zapisz_plik = QPushButton("Zapisz plik…")
        self.zapisz_plik.clicked.connect(self._zapisz_plik)
        self.archiwizuj = QPushButton("Archiwizuj")
        self.eksport = QPushButton("Eksportuj archiwum…")
        self.import_zip = QPushButton("Importuj archiwum…")
        self.import_zip.clicked.connect(self._importuj)
        self.archiwum = QCheckBox("Pokaż archiwalne")
        for control in (
            self.dodaj,
            self.podglad,
            self.zapisz_plik,
            self.archiwizuj,
            self.eksport,
            self.import_zip,
            self.archiwum,
        ):
            row.addWidget(control)
        row.addStretch()
        box.addLayout(row)
        filters = QHBoxLayout()
        self.szukaj = QLineEdit()
        self.szukaj.setPlaceholderText("Szukaj nazwy dokumentu lub pliku…")
        self.szukaj.setAccessibleName("Wyszukaj dokument GPSR")
        self.szukaj.setClearButtonEnabled(True)
        self.rodzaj = QComboBox()
        self.rodzaj.addItems(("Wszystkie rodzaje", *TYPY))
        self.rodzaj.setAccessibleName("Filtr rodzaju dokumentu GPSR")
        self.wyczysc = QPushButton("Wyczyść filtry")
        self.wyczysc.clicked.connect(self._wyczysc_filtry)
        filters.addWidget(self.szukaj, 1)
        filters.addWidget(self.rodzaj)
        filters.addWidget(self.wyczysc)
        box.addLayout(filters)
        self.tabela = QTableWidget(0, 5)
        self.tabela.setHorizontalHeaderLabels(["Dokument", "Rodzaj", "Rozmiar", "Dodano", "Status"])
        self.tabela.verticalHeader().hide()
        self.tabela.verticalHeader().setDefaultSectionSize(42)
        self.tabela.setShowGrid(False)
        self.tabela.setAccessibleName("Lokalne dokumenty GPSR producenta")
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.setColumnWidth(0, 300)
        self.tabela.setColumnWidth(1, 180)
        self.tabela.setColumnWidth(3, 170)
        box.addWidget(self.tabela, 1)
        self.info = QLabel("Odczytywanie…")
        self.info.setWordWrap(True)
        box.addWidget(self.info)
        self.zamknij = QPushButton("Zamknij")
        self.zamknij.clicked.connect(self.reject)
        box.addWidget(self.zamknij, 0, Qt.AlignmentFlag.AlignRight)
        self.dodaj.clicked.connect(self._dodaj)
        self.podglad.clicked.connect(self._podglad)
        self.tabela.cellDoubleClicked.connect(lambda *_: self._podglad())
        self.archiwizuj.clicked.connect(self._archiwizuj)
        self.eksport.clicked.connect(self._eksportuj)
        self.archiwum.toggled.connect(self.odswiez)
        self.tabela.currentCellChanged.connect(self._przyciski)
        self.szukaj.textChanged.connect(self._filtruj)
        self.rodzaj.currentIndexChanged.connect(self._filtruj)
        self.odswiez()

    def _przyciski(self, *_: object) -> None:
        selected = self._wybrany()
        for w in (self.dodaj, self.eksport, self.import_zip, self.archiwum, self.zamknij):
            w.setEnabled(not self.trwa)
        for control in (self.szukaj, self.rodzaj, self.wyczysc):
            control.setEnabled(not self.trwa)
        self.zapisz_plik.setEnabled(not self.trwa and selected is not None)
        self.podglad.setEnabled(not self.trwa and selected is not None)
        self.archiwizuj.setEnabled(not self.trwa and selected is not None)
        self.archiwizuj.setText("Przywróć" if selected and not selected.aktywny else "Archiwizuj")

    def _wybrany(self) -> DokumentGPSR | None:
        row = self.tabela.currentRow()
        return (
            self.docs[row]
            if 0 <= row < len(self.docs) and not self.tabela.isRowHidden(row)
            else None
        )

    def _zadanie(self, praca: Callable[[], object], sukces: Callable[[object], None]) -> None:

        if self.trwa:
            return
        self.trwa = True
        self.info.setText("Operacja w toku…")
        self._przyciski()

        def ok(value: object) -> None:
            if isValid(self):
                self.trwa = False
                self._komunikat = ""
                sukces(value)
                self._przyciski()

        def fail(kod: str, message: str) -> None:
            if isValid(self):
                self.trwa = False
                self._komunikat = message
                self.info.setText(message)
                self._przyciski()

        self.uruchom(praca, ok, fail)

    def odswiez(self) -> None:
        archived = self.archiwum.isChecked()

        def ok(value: object) -> None:
            self.docs = cast(tuple[DokumentGPSR, ...], value)
            self.tabela.setRowCount(len(self.docs))
            for i, d in enumerate(self.docs):
                for col, text in enumerate(
                    (
                        d.nazwa,
                        d.typ,
                        f"{d.rozmiar / 1024:.1f} KiB",
                        data_producenta(d.dodano_utc),
                        "Zapisany" if d.aktywny else "Archiwalny",
                    )
                ):
                    item = QTableWidgetItem(text)
                    item.setToolTip(
                        "<pre>" + escape(f"{d.plik}\nSHA-256: {d.sha256}\nID: {d.id}") + "</pre>"
                    )
                    if col == 2:
                        item.setFont(font_danych(item.font()))
                    self.tabela.setItem(i, col, item)
            if self.docs:
                row = next((i for i, d in enumerate(self.docs) if d.id == self._selected), 0)
                self.tabela.setCurrentCell(row, 0)
            self._komunikat = self._notice
            self._notice = ""
            self._filtruj()

        self._zadanie(lambda: self.service.lista(self.producent.id, archived), ok)

    def _wyczysc_filtry(self) -> None:
        self.szukaj.clear()
        self.rodzaj.setCurrentIndex(0)

    def _filtruj(self) -> None:
        text = self.szukaj.text().strip().casefold()
        kind = self.rodzaj.currentText() if self.rodzaj.currentIndex() else None
        visible = []
        for i, d in enumerate(self.docs):
            matched = (kind is None or d.typ == kind) and text in (
                d.nazwa + " " + d.plik
            ).casefold()
            self.tabela.setRowHidden(i, not matched)
            if matched:
                visible.append(i)
        if self.tabela.currentRow() not in visible:
            self.tabela.setCurrentCell(visible[0] if visible else -1, 0 if visible else -1)
        self.info.setText(
            f"Wyświetlono {len(visible)} z {len(self.docs)} dokumentów · bez oceny zgodności GPSR. "
            + self._komunikat
        )
        self._przyciski()

    def _zapisz_plik(self) -> None:
        d = self._wybrany()
        if self.trwa or d is None:
            return
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Zapisz kopię dokumentu",
            f"dokument-{d.id}.{d.format}",
            f"Dokument (*.{d.format})",
        )
        if path:
            self._zadanie(
                lambda: self.service.zapisz_plik(self.producent.id, d.id, Path(path)),
                lambda _: self.info.setText("Zapisano oryginalną kopię dokumentu."),
            )

    def _dodaj(self) -> None:
        if self.trwa:
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Dokument producenta", "", "Dokumenty (*.pdf *.png *.jpg *.jpeg)"
        )
        if not path:
            return
        form = QDialog(self)
        form.setWindowTitle("Dodaj dokument")
        layout = QVBoxLayout(form)
        fields = QFormLayout()
        nazwa = QLineEdit(Path(path).stem)
        nazwa.setMaxLength(200)
        typ = QComboBox()
        typ.addItems(TYPY)
        fields.addRow("Nazwa", nazwa)
        fields.addRow("Rodzaj", typ)
        layout.addLayout(fields)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("Dodaj lokalnie")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Anuluj")
        buttons.accepted.connect(form.accept)
        buttons.rejected.connect(form.reject)
        layout.addWidget(buttons)
        if form.exec() == QDialog.DialogCode.Accepted:
            name, kind = nazwa.text(), typ.currentText()

            def ok(value: object) -> None:
                d = cast(DokumentGPSR, value)
                self._selected = d.id
                self._notice = (
                    "Plik jest w archiwum — możesz go przywrócić."
                    if not d.aktywny
                    else "Zapisano plik; identyczne kopie są pomijane."
                )
                self.archiwum.blockSignals(True)
                self.archiwum.setChecked(not d.aktywny)
                self.archiwum.blockSignals(False)
                self._zmiana()

            self._zadanie(lambda: self.service.dodaj(self.producent.id, Path(path), name, kind), ok)
        form.deleteLater()

    def _zmiana(self) -> None:

        self._zmieniono()
        self.odswiez()

    def _podglad(self) -> None:
        d = self._wybrany()
        if d is None or self.trwa:
            return

        def ok(value: object) -> None:
            doc, data = cast(tuple[DokumentGPSR, bytes], value)
            preview = PodgladDokumentu(self, doc, data)
            preview.exec()
            preview.deleteLater()

        self._zadanie(lambda: self.service.pobierz(self.producent.id, d.id), ok)

    def _archiwizuj(self) -> None:
        d = self._wybrany()
        if d is not None and not self.trwa:
            self._zadanie(
                lambda: self.service.aktywnosc(self.producent.id, d.id, not d.aktywny),
                lambda _: self._zmiana(),
            )

    def _eksportuj(self) -> None:
        if self.trwa:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Eksport archiwum GPSR", "Dokumenty-GPSR.zip", "Archiwum ZIP (*.zip)"
        )
        if path:
            self._zadanie(
                lambda: self.service.eksportuj(self.producent.id, Path(path)),
                lambda _: self.info.setText("Zapisano archiwum wraz z dokumentami archiwalnymi."),
            )

    def _importuj(self) -> None:
        if self.trwa:
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Import archiwum GPSR VexLab", "", "Archiwum ZIP (*.zip)"
        )
        if not path:
            return

        def plan_gotowy(value: object) -> None:
            plan = cast(PlanImportuGPSR, value)
            liczba = len(plan.dokumenty)
            archiwalne = sum(not d.aktywny for d, _ in plan.dokumenty)
            size = sum(len(data) for _, data in plan.dokumenty) / 1024**2
            question = QMessageBox(self)
            question.setWindowTitle("Potwierdź import dokumentów")
            question.setTextFormat(Qt.TextFormat.PlainText)
            question.setText(
                f"Producent docelowy: {self.producent.nazwa}\n"
                f"Dokumenty: {liczba} (archiwalne: {archiwalne}) · {size:.2f} MiB\n"
                f"ID producenta źródłowego: {plan.zrodlo}\n\n"
                "Nowe dokumenty zostaną przypisane do wybranego producenta. "
                "Identyczne pliki zostaną pominięte bez zmiany ich danych i aktywności. "
                "Zachowane będą źródłowe daty i statusy."
            )
            question.setDetailedText("\n".join(d.nazwa for d, _ in plan.dokumenty))
            confirm = question.addButton("Importuj lokalnie", QMessageBox.ButtonRole.AcceptRole)
            cancel = question.addButton("Anuluj", QMessageBox.ButtonRole.RejectRole)
            question.setDefaultButton(cancel)
            question.exec()
            accepted = question.clickedButton() is confirm
            question.deleteLater()
            if accepted:

                def zapisano(value: object) -> None:
                    dodano = cast(int, value)
                    self._notice = f"Import: dodano {dodano}, pominięto {liczba - dodano}."
                    self.archiwum.blockSignals(True)
                    self.archiwum.setChecked(True)
                    self.archiwum.blockSignals(False)
                    self._zmiana()

                self._zadanie(lambda: self.service.importuj(plan), zapisano)
            else:
                self.info.setText("Anulowano import. Biblioteka bez zmian.")

        self._zadanie(
            lambda: self.service.przygotuj_import(self.producent.id, Path(path)), plan_gotowy
        )

    def reject(self) -> None:
        if not self.trwa:
            super().reject()
