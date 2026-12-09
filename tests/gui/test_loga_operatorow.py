from pathlib import Path
from xml.etree import ElementTree

from PySide6.QtSvg import QSvgRenderer

from vexlab.gui.loga_operatorow import LogoOperatora, logo_dostawy, logo_platnosci


def test_rozpoznanie_nie_myli_operatorow_i_kurierow():
    assert logo_platnosci("AF") == "finance"
    assert logo_platnosci("PAYU") == "payu"
    assert logo_platnosci("ALLEGRO_PAY") == ""
    assert logo_dostawy("Allegro dostawa zagraniczna", "FoxPost Box hu1209") == "foxpost"
    assert logo_dostawy("Allegro Paczkomaty InPost", "WAW123A") == "inpost"
    assert logo_dostawy("Dostawa", "UPSIDE123") == ""
    assert logo_dostawy("DHL", "DPD") == ""
    assert logo_dostawy("Allegro One Box", "AL001") == "one"


def test_lokalne_loga_sa_poprawne_i_czyszcza_sie(qtbot):
    badge = LogoOperatora()
    qtbot.addWidget(badge)
    assets = Path(__file__).parents[2] / "src/vexlab/gui/zasoby/operatorzy"
    for path in assets.glob("*.svg"):
        tree = ElementTree.parse(path)
        for node in tree.iter():
            assert node.tag.split("}")[-1] not in {"script", "image", "foreignObject"}
        assert QSvgRenderer(str(path)).isValid()
        badge.ustaw(path.stem)
        assert badge.pixmap() is not None and not badge.pixmap().isNull()
    badge.ustaw("finance")
    assert badge.accessibleName() == "Allegro Finance"
    badge.ustaw("")
    assert badge.isHidden()
    assert badge.accessibleName() == ""
