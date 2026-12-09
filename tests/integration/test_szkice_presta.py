"""Syntetyczny Webservice 1.6; brak połączeń z rzeczywistym sklepem."""

import copy
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier, Lock
from xml.etree import ElementTree as ET

import pytest

from vexlab.adaptery.dziennik_presta import DziennikPrestaSQLite
from vexlab.kanaly.szkice_presta import SzkicePrestaAPI
from vexlab.przypadki_uzycia.media import ZdjecieDane
from vexlab.przypadki_uzycia.prestashop import BladPresta, KonfiguracjaPresta, OdpowiedzPresta
from vexlab.przypadki_uzycia.szkice_presta import OfertaPresta, WyslijProduktyPresta, ZapisPresta


class Obrazy:
    def pobierz_obraz(self, url):
        return ZdjecieDane(url, b"\xff\xd8syntetyczny-jpeg", b"miniatura")


class Sklep:
    def __init__(self):
        self.calls = []
        self.products = {}
        self.stock = {}
        self.counter = 100
        self.image_counter = 1000
        self.fail = ""
        self.iso = "PLN"
        self.lang = "1"
        self.active_after_image = False
        self.shared = False
        self.barrier = None
        self._lock = Lock()

    def reply(self, node):
        return OdpowiedzPresta(200, ET.tostring(node, encoding="utf-8"))

    def zadanie(self, k, metoda, resource, params, dane=b"", typ="application/xml"):
        self.calls.append((metoda, resource, dict(params), dane))
        root = ET.Element("prestashop")
        if resource.startswith("shops/"):
            row = ET.SubElement(root, "shop")
            for key, value in (("id", k.sklep), ("id_shop_group", "1")):
                ET.SubElement(row, key).text = value
        elif resource == "configurations":
            rows = ET.SubElement(root, "configurations")
            row = ET.SubElement(rows, "configuration")
            name = params["filter[name]"].strip("[]")
            for key, value in (
                ("name", name),
                ("value", self.lang if name == "PS_LANG_DEFAULT" else "1"),
                ("id_shop", "0"),
                ("id_shop_group", "0"),
            ):
                ET.SubElement(row, key).text = value
        elif resource.startswith("currencies/"):
            row = ET.SubElement(root, "currency")
            for key, value in (("id", "1"), ("iso_code", self.iso), ("active", "1")):
                ET.SubElement(row, key).text = value
        elif resource in {"manufacturers", "tax_rule_groups"}:
            rows = ET.SubElement(root, resource)
            row = ET.SubElement(
                rows, "manufacturer" if resource == "manufacturers" else "tax_rule_group"
            )
            for key, value in (("id", "2"), ("name", "Testowy"), ("active", "1")):
                ET.SubElement(row, key).text = value
        elif resource == "products" and metoda == "GET":
            rows = ET.SubElement(root, "products")
            sku = params["filter[reference]"].strip("[]")
            for ident, product in tuple(self.products.items()):
                if product.findtext("reference").casefold() == sku.casefold():
                    row = ET.SubElement(rows, "product")
                    ET.SubElement(row, "id").text = ident
                    ET.SubElement(row, "reference").text = product.findtext("reference")
            if self.barrier:
                self.barrier.wait(timeout=5)
        elif resource == "products" and metoda == "POST":
            if self.fail == "403":
                return OdpowiedzPresta(403, b"")
            with self._lock:
                self.counter += 1
                ident = str(self.counter)
                product = ET.fromstring(dane).find("product")
                assert product.findtext("active") == "0"
                assert product.find("quantity") is None
                ET.SubElement(product, "id").text = ident
                self.products[ident] = product
                self.stock[ident] = 0
            if self.fail == "create-timeout":
                raise BladPresta("SIEC", "Timeout po utworzeniu")
            root.append(copy.deepcopy(product))
        elif resource.startswith("products/"):
            ident = resource.split("/")[1]
            product = copy.deepcopy(self.products[ident])
            # PS może zwracać cenę bez końcowych zer.
            product.find("price").text = str(float(product.findtext("price")))
            root.append(product)
        elif resource == "stock_availables":
            ident = params["filter[id_product]"].strip("[]")
            rows = ET.SubElement(root, "stock_availables")
            row = ET.SubElement(rows, "stock_available")
            for key, value in (
                ("id", str(int(ident) + 500)),
                ("id_product", ident),
                ("id_product_attribute", "0"),
                ("id_shop", "0" if self.shared else k.sklep),
                ("id_shop_group", "1" if self.shared else "0"),
                ("quantity", str(self.stock[ident])),
                ("depends_on_stock", "0"),
                ("out_of_stock", "0"),
            ):
                ET.SubElement(row, key).text = value
        elif resource.startswith("stock_availables/") and metoda == "PUT":
            row = ET.fromstring(dane).find("stock_available")
            self.stock[row.findtext("id_product")] = int(row.findtext("quantity"))
            if self.fail == "stock-timeout":
                raise BladPresta("SIEC", "Timeout po zapisie ilości")
            root.append(row)
        elif resource.startswith("images/products/") and metoda == "POST":
            ident = resource.split("/")[-1]
            assert 'name="image"' in dane.decode("latin1")
            self.image_counter += 1
            product = self.products[ident]
            assoc = product.find("associations")
            rows = assoc.find("images")
            if rows is None:
                rows = ET.SubElement(assoc, "images")
            ET.SubElement(ET.SubElement(rows, "image"), "id").text = str(self.image_counter)
            if self.active_after_image:
                product.find("active").text = "1"
            if self.fail == "image-timeout":
                raise BladPresta("SIEC", "Timeout po dodaniu zdjęcia")
            row = ET.SubElement(root, "image")
            ET.SubElement(row, "id").text = str(self.image_counter)
        else:
            raise AssertionError((metoda, resource))
        return self.reply(root)


@pytest.fixture
def sklep(tmp_path):
    http = Sklep()
    api = SzkicePrestaAPI(http)
    dziennik = DziennikPrestaSQLite(tmp_path / "rejestr.sqlite3")
    uc = WyslijProduktyPresta(api, dziennik, Obrazy())
    k = KonfiguracjaPresta("https://sklep.example/", "a" * 32, "1", "1", "2").sprawdz()
    o = OfertaPresta(
        "TEST-1",
        "Produkt do sklepu",
        "<p>Opis sklepu</p>",
        ean="5901234123457",
        netto="100",
        waluta="PLN",
        ilosc=3,
        kategoria="2",
        zdjecia=("https://images.example/1.jpg", "https://images.example/2.jpg"),
    )
    return uc, http, k, o


def zapisy(http, resource):
    return [c for c in http.calls if c[0] == "POST" and c[1].startswith(resource)]


def test_wysylka_nieaktywna_z_cena_netto_iloscia_i_zdjeciami_potem_restart(sklep):
    uc, http, k, o = sklep
    w = uc.wykonaj(k, o, lambda: False)
    assert w.stan == "Nieaktywne" and w.ident == "101"
    assert len(zapisy(http, "products")) == 1 and len(zapisy(http, "images")) == 2
    assert http.products[w.ident].findtext("active") == "0" and http.stock[w.ident] == 3
    uc2 = WyslijProduktyPresta(uc.api, DziennikPrestaSQLite(uc.dziennik.plik), Obrazy())
    assert uc2.wykonaj(k, o, lambda: False).stan == "Nieaktywne"
    assert len(zapisy(http, "products")) == 1 and len(zapisy(http, "images")) == 2
    assert not any(c[0] in {"DELETE", "PATCH"} for c in http.calls)


def test_juz_istniejacy_sku_nie_jest_nadpisywany_nawet_gdy_aktywny(sklep):
    uc, http, k, o = sklep
    uc.wykonaj(k, o, lambda: False)
    http.products["101"].find("active").text = "1"
    inne = replace(o, tytul="Inny", netto="200")
    key = uc.klucz(k, o.sku)
    # Nowy rejestr reprezentuje istniejący produkt, którego aplikacja nie utworzyła.
    with uc.dziennik._polaczenie() as conn:
        conn.execute("DELETE FROM proby WHERE klucz=?", (key,))
        conn.commit()
    before = len(http.calls)
    w = uc.wykonaj(k, inne, lambda: False)
    assert w.stan == "Już w sklepie" and http.products["101"].findtext("active") == "1"
    assert all(c[0] == "GET" for c in http.calls[before:])


def test_timeout_tworzenia_nie_powtarza_post_i_nie_przejmuje_produktu_po_samym_sku(sklep):
    uc, http, k, o = sklep
    http.fail = "create-timeout"
    with pytest.raises(BladPresta):
        uc.wykonaj(k, o, lambda: False)
    http.fail = ""
    w = uc.wykonaj(k, o, lambda: False, sprawdzenie=True)
    assert w.stan == "Sprawdź wynik" and w.ident == "101"
    uc.wykonaj(k, o, lambda: False)
    assert len(zapisy(http, "products")) == 1
    assert not zapisy(http, "images") and http.stock["101"] == 0


def test_timeout_ilosci_potwierdza_get_bez_drugiego_put(sklep):
    uc, http, k, o = sklep
    o = replace(o, zdjecia=())
    http.fail = "stock-timeout"
    with pytest.raises(BladPresta):
        uc.wykonaj(k, o, lambda: False)
    http.fail = ""
    before = len(http.calls)
    assert uc.wykonaj(k, o, lambda: False, sprawdzenie=True).stan == "Nieaktywne"
    assert all(c[0] == "GET" for c in http.calls[before:])
    assert len([c for c in http.calls if c[0] == "PUT"]) == 1


def test_timeout_zdjecia_nie_duplikuje_galerii(sklep):
    uc, http, k, o = sklep
    http.fail = "image-timeout"
    with pytest.raises(BladPresta):
        uc.wykonaj(k, o, lambda: False)
    http.fail = ""
    assert "sprawdź zdjęcia" in uc.wykonaj(k, o, lambda: False).stan
    assert len(zapisy(http, "images")) == 1


@pytest.mark.parametrize("zmiana", ["waluta", "jezyk", "wspoldzielony", "aktywacja"])
def test_ochrona_waluty_jezyka_stock_i_statusu(sklep, zmiana):
    uc, http, k, o = sklep
    if zmiana == "waluta":
        http.iso = "EUR"
    elif zmiana == "jezyk":
        http.lang = "2"
    elif zmiana == "wspoldzielony":
        http.shared = True
    else:
        http.active_after_image = True
    with pytest.raises(BladPresta):
        uc.wykonaj(k, o, lambda: False)
    if zmiana in {"waluta", "jezyk"}:
        assert not zapisy(http, "products")
    if zmiana == "wspoldzielony":
        assert not any(c[0] == "PUT" for c in http.calls)


def test_odmowa_uprawnien_moze_byc_jawnie_ponowiona_po_naprawie(sklep):
    uc, http, k, o = sklep
    http.fail = "403"
    with pytest.raises(BladPresta):
        uc.wykonaj(k, o, lambda: False)
    assert uc.dziennik.odczytaj(uc.klucz(k, o.sku)).pending == "gotowy"
    http.fail = ""
    assert uc.wykonaj(k, o, lambda: False).stan == "Nieaktywne"
    assert len(http.products) == 1


def test_zmienione_dane_nie_powtarzaja_tworzenia(sklep):
    uc, http, k, o = sklep
    uc.wykonaj(k, o, lambda: False)
    assert uc.wykonaj(k, replace(o, netto="200"), lambda: False).stan == "Sprawdź wynik"
    assert len(zapisy(http, "products")) == 1


def test_jedna_rezerwacja_przy_rownoleglych_probkach(sklep):
    uc, http, k, o = sklep
    http.barrier = Barrier(2)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: uc.wykonaj(k, o, lambda: False), range(2)))
    assert any(r.stan == "Nieaktywne" for r in results)
    assert len(zapisy(http, "products")) == 1


def test_ponowne_sprawdzenie_nie_nadpisuje_zmienionej_ilosci(sklep):
    uc, http, k, o = sklep
    uc.wykonaj(k, o, lambda: False)
    http.stock["101"] = 1
    before = len(http.calls)
    assert "sprawdź ilość" in uc.wykonaj(k, o, lambda: False, sprawdzenie=True).stan
    assert all(c[0] == "GET" for c in http.calls[before:])


def test_cas_nie_pozwala_dwom_procesom_przejac_tego_samego_etapu(sklep):
    uc, http, k, o = sklep
    key = uc.klucz(k, o.sku)
    old = ZapisPresta(o.odcisk, pending="gotowy")
    assert uc.dziennik.rezerwuj(key, old)
    new = replace(old, pending="produkt")
    with ThreadPoolExecutor(max_workers=2) as pool:
        result = list(pool.map(lambda _: uc.dziennik.porownaj_i_zapisz(key, old, new), range(2)))
    assert sum(result) == 1
