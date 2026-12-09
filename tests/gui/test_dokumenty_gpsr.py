import pytest
from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QDialog, QFileDialog, QWidget

from vexlab.adaptery.dokumenty_gpsr_sqlite import DokumentyGPSRSQLite
from vexlab.adaptery.katalog_sqlite import KatalogSQLite
from vexlab.adaptery.pliki_gpsr import LokalnePlikiGPSR
from vexlab.gui.producenci import StronaProducentow
from vexlab.przypadki_uzycia.dokumenty_gpsr import DokumentyProducenta
from vexlab.przypadki_uzycia.producenci import DaneProducenta, RejestrProducentow
from vexlab.rdzen.kontrakty import BladTechniczny


@pytest.fixture
def page(qtbot, tmp_path):
    root = QWidget()
    qtbot.addWidget(root)
    repo = KatalogSQLite(tmp_path / "k.sqlite3")
    reg = RejestrProducentow(repo)
    a = reg.dodaj(DaneProducenta("Producent dokumentów"))
    docs = DokumentyProducenta(
        repo, DokumentyGPSRSQLite(tmp_path / "gpsr.sqlite3"), LokalnePlikiGPSR()
    )
    jobs = []
    w = StronaProducentow(reg, lambda *a: jobs.append(a), root, dokumenty_gpsr=docs)
    w._root_test = root
    w.resize(1100, 700)
    root.show()
    w.show()
    w.odswiez()
    image = QImage(100, 50, QImage.Format.Format_RGB32)
    image.fill(QColor("#3B82F6"))
    path = tmp_path / "instrukcja.png"
    assert image.save(str(path))
    return w, docs, a, path, jobs


def drain(jobs):
    while jobs:
        f, ok, bad = jobs.pop(0)
        try:
            value = f()
        except BladTechniczny as exc:
            bad("GPSR", str(exc))
        else:
            ok(value)


def test_dokumenty_z_przycisku_licznik_archiwum_i_przywrocenie(page, monkeypatch):
    w, _, _, path, jobs = page
    drain(jobs)
    assert w.inspector.dokumenty.isEnabled()
    assert w.inspector.pola["Dokumenty GPSR"].text() == "0"
    w.inspector.dokumenty.click()
    dialog = w.dialog_dokumentow
    drain(jobs)
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a: (str(path), ""))
    monkeypatch.setattr(QDialog, "exec", lambda *a: QDialog.DialogCode.Accepted)
    dialog.dodaj.click()
    drain(jobs)
    assert dialog.tabela.rowCount() == 1
    assert w.inspector.pola["Dokumenty GPSR"].text() == "1"
    assert "nie oceniono" in w.inspector.status_gpsr.text()
    assert "komplet" not in w.inspector.status_gpsr.text()
    dialog.archiwizuj.click()
    drain(jobs)
    assert dialog.tabela.rowCount() == 0 and w.inspector.pola["Dokumenty GPSR"].text() == "0"
    dialog.archiwum.setChecked(True)
    drain(jobs)
    assert dialog.archiwizuj.text() == "Przywróć"
    dialog.archiwizuj.click()
    drain(jobs)
    assert w.inspector.pola["Dokumenty GPSR"].text() == "1"
    dialog.reject()
    assert w.dialog_dokumentow is None


def test_blad_importu_nie_dodaje_wiersza_i_pozwala_zamknac(page, monkeypatch):
    w, _, _, path, jobs = page
    drain(jobs)
    w.inspector.dokumenty.click()
    drain(jobs)
    d = w.dialog_dokumentow
    path.write_bytes(b"bad")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a: (str(path), ""))
    monkeypatch.setattr(QDialog, "exec", lambda *a: QDialog.DialogCode.Accepted)
    d.dodaj.click()
    assert d.trwa and not d.dodaj.isEnabled()
    d.reject()
    assert w.dialog_dokumentow is d
    drain(jobs)
    assert not d.trwa and not d.tabela.rowCount() and "tylko" in d.info.text()
    d.reject()
    assert w.dialog_dokumentow is None


def test_blad_biblioteki_nie_blokuje_rejestru_producentow(page, monkeypatch):
    w, docs, a, _, jobs = page

    def fail():
        raise BladTechniczny("Biblioteka niedostępna")

    monkeypatch.setattr(docs, "liczby", fail)
    w.odswiez()
    drain(jobs)
    assert w.model.rowCount() == 1 and w.inspector.producent.id == a.id
    assert w.kpi["wszyscy"].liczba.text() == "1"
    assert w.inspector.pola["Dokumenty GPSR"].text() == "—"
    assert "Biblioteka" in w.info.text()


def test_eksport_z_gui_i_anulowanie_bez_zapisu(page, monkeypatch, tmp_path):
    w, docs, a, path, jobs = page
    docs.dodaj(a.id, path, "Instrukcja", "Instrukcja")
    drain(jobs)
    w.inspector.dokumenty.click()
    drain(jobs)
    d = w.dialog_dokumentow
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a: ("", ""))
    d.eksport.click()
    assert not jobs and not d.trwa
    target = tmp_path / "archiwum.zip"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a: (str(target), ""))
    d.eksport.click()
    drain(jobs)
    assert target.is_file() and "Zapisano" in d.info.text()


def test_podglad_pdf_zamyka_urzadzenie_przed_usunieciem(qtbot, tmp_path):
    from datetime import UTC, datetime
    from uuid import uuid4

    from PySide6.QtGui import QPainter, QPdfWriter
    from PySide6.QtPdf import QPdfDocument

    from vexlab.gui.dokumenty_gpsr import PodgladDokumentu
    from vexlab.przypadki_uzycia.dokumenty_gpsr import DokumentGPSR

    p = tmp_path / "test.pdf"
    writer = QPdfWriter(str(p))
    painter = QPainter(writer)
    painter.drawText(100, 100, "Testowy dokument")
    painter.end()
    del writer
    raw = p.read_bytes()
    d = DokumentGPSR(
        uuid4(),
        uuid4(),
        "Test",
        "Instrukcja",
        p.name,
        "pdf",
        len(raw),
        "",
        datetime.now(UTC).isoformat(),
    )
    root = QWidget()
    qtbot.addWidget(root)
    preview = PodgladDokumentu(root, d, raw)
    qtbot.addWidget(preview)
    preview.show()
    assert preview.pdf.pageCount() == 1 and preview.buffer.isOpen()
    preview.reject()
    assert preview.pdf.status() == QPdfDocument.Status.Null and not preview.buffer.isOpen()


@pytest.mark.parametrize("accept", [False, True])
def test_import_zip_wymaga_potwierdzenia_i_odswieza_licznik(page, monkeypatch, tmp_path, accept):
    from PySide6.QtWidgets import QMessageBox

    w, docs, a, path, jobs = page
    source = w.rejestr.dodaj(DaneProducenta("Źródło archiwum"))
    docs.dodaj(source.id, path, "Dokument z kopii", "Instrukcja")
    archive = tmp_path / "backup.zip"
    docs.eksportuj(source.id, archive)
    drain(jobs)
    w.inspector.dokumenty.click()
    drain(jobs)
    dialog = w.dialog_dokumentow
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a: (str(archive), ""))
    seen = []

    def preview(box):
        seen.append(box.text())
        assert not docs.lista(a.id, True)
        return 0

    monkeypatch.setattr(QMessageBox, "exec", preview)
    monkeypatch.setattr(
        QMessageBox,
        "clickedButton",
        lambda box: next(
            b for b in box.buttons() if b.text() == ("Importuj lokalnie" if accept else "Anuluj")
        ),
    )
    dialog.import_zip.click()
    assert dialog.trwa and not dialog.import_zip.isEnabled()
    drain(jobs)
    assert seen and a.nazwa in seen[0]
    assert len(docs.lista(a.id, True)) == int(accept)
    assert w.inspector.pola["Dokumenty GPSR"].text() == str(int(accept))
    assert ("dodano 1" if accept else "Anulowano") in dialog.info.text()


def test_filtry_lokalne_nie_wykonuja_zadan_i_wylaczaja_ukryte_akcje(page):
    w, docs, a, path, jobs = page
    docs.dodaj(a.id, path, "Instrukcja EVOTECH", "Instrukcja")
    image = QImage(30, 30, QImage.Format.Format_RGB32)
    image.fill(QColor("red"))
    assert image.save(str(path))
    archived = docs.dodaj(a.id, path, "Deklaracja", "Deklaracja")
    docs.aktywnosc(a.id, archived.id, False)
    drain(jobs)
    w.inspector.dokumenty.click()
    drain(jobs)
    d = w.dialog_dokumentow
    d.szukaj.setText("evotech")
    assert d._wybrany().nazwa == "Instrukcja EVOTECH" and not jobs
    d.rodzaj.setCurrentText("Deklaracja")
    assert d._wybrany() is None
    assert not d.podglad.isEnabled() and not d.zapisz_plik.isEnabled()
    assert not d.archiwizuj.isEnabled() and "0 z 1" in d.info.text() and not jobs
    d.szukaj.clear()
    d.archiwum.setChecked(True)
    drain(jobs)
    assert d._wybrany().id == archived.id
    assert d.archiwizuj.text() == "Przywróć" and "1 z 2" in d.info.text()
    d.odswiez()
    drain(jobs)
    assert d.rodzaj.currentText() == "Deklaracja" and d._wybrany().id == archived.id
    d.wyczysc.click()
    assert "2 z 2" in d.info.text() and not jobs
    d.szukaj.setText(path.name.upper())
    assert "2 z 2" in d.info.text() and not jobs


def test_zapis_pojedynczego_pliku_z_gui_i_anulowanie(page, monkeypatch, tmp_path):
    w, docs, a, path, jobs = page
    raw = path.read_bytes()
    docs.dodaj(a.id, path, "Dokument", "Instrukcja")
    drain(jobs)
    w.inspector.dokumenty.click()
    drain(jobs)
    d = w.dialog_dokumentow
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a: ("", ""))
    d.zapisz_plik.click()
    assert not jobs and not d.trwa
    target = tmp_path / "kopia.png"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a: (str(target), ""))
    d.zapisz_plik.click()
    assert d.trwa and not d.zapisz_plik.isEnabled()
    drain(jobs)
    assert target.read_bytes() == raw and "Zapisano" in d.info.text()
    d.zapisz_plik.click()
    drain(jobs)
    assert target.read_bytes() == raw and "Nie zapisano" in d.info.text()
    d.szukaj.setText("brak")
    assert "Nie zapisano" in d.info.text() and not d.zapisz_plik.isEnabled()
