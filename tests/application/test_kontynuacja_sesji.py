from dataclasses import replace

from vexlab.przypadki_uzycia.allegro import (
    AplikacjaAllegro,
    KontoAllegro,
    SesjaAllegro,
    SrodowiskoAllegro,
    kontynuacja_sesji,
)


def test_odnowienie_wymaga_tego_samego_konta_srodowiska_i_uprawnien():
    app = AplikacjaAllegro("klient-testowy", "sekret-testowy", zapis_szkicow=True)
    old = SesjaAllegro(KontoAllegro("1", "testowe"), app.srodowisko, "stary", 100, aplikacja=app)
    new = replace(old, token="nowy", wygasa=900)
    assert kontynuacja_sesji(old, new)
    assert not kontynuacja_sesji(old, replace(new, konto=KontoAllegro("2", "inne")))
    assert not kontynuacja_sesji(old, replace(new, srodowisko=SrodowiskoAllegro.SANDBOX))
    assert not kontynuacja_sesji(old, replace(new, aplikacja=replace(app, zapis_szkicow=False)))
    assert not kontynuacja_sesji(old, replace(new, aplikacja=None))
