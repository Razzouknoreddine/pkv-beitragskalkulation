from itertools import pairwise

import pytest

from pkv_kalkulation import (
    Kostenzuschlaege,
    beispiel_rechnungsgrundlagen,
    bruttopraemie,
    nettopraemie,
    normierte_nettopraemie,
    praemientabelle,
)


@pytest.fixture
def rg():
    return beispiel_rechnungsgrundlagen()


def test_nettopraemie_ist_G_mal_normierte_praemie(rg):
    assert nettopraemie(rg, 35) == pytest.approx(
        rg.grundkopfschaden * normierte_nettopraemie(rg, 35)
    )


def test_praemie_steigt_mit_eintrittsalter(rg):
    praemien = [nettopraemie(rg, x) for x in range(20, 66, 5)]
    assert all(a < b for a, b in pairwise(praemien))


def test_hoeherer_zins_senkt_praemie(rg):
    assert nettopraemie(rg.mit(rechnungszins=0.035), 30) < nettopraemie(
        rg.mit(rechnungszins=0.01), 30
    )


def test_praemie_skaliert_linear_mit_grundkopfschaden(rg):
    assert nettopraemie(rg.mit(grundkopfschaden=2 * rg.grundkopfschaden), 40) == pytest.approx(
        2 * nettopraemie(rg, 40)
    )


def test_bruttopraemie_ohne_zuschlaege_gleich_netto(rg):
    assert bruttopraemie(rg, 30, Kostenzuschlaege()) == pytest.approx(nettopraemie(rg, 30))


def test_bruttopraemie_liegt_ueber_netto(rg):
    assert bruttopraemie(rg, 30) > nettopraemie(rg, 30)


def test_gesetzlicher_zuschlag_nur_bis_alter_60(rg):
    z = Kostenzuschlaege(gesetzlicher_zuschlag=0.10)
    assert bruttopraemie(rg, 60, z) == pytest.approx(1.10 * nettopraemie(rg, 60))
    assert bruttopraemie(rg, 61, z) == pytest.approx(nettopraemie(rg, 61))


def test_zu_hohe_zuschlaege_werden_abgelehnt(rg):
    with pytest.raises(ValueError, match="Kostenzuschläge"):
        bruttopraemie(rg, 30, Kostenzuschlaege(beta=0.6, gamma=0.5))


def test_praemientabelle(rg):
    tabelle = praemientabelle(rg, [20, 40, 60])
    assert list(tabelle.index) == [20, 40, 60]
    assert (tabelle["bruttopraemie_monat"] * 12).equals(tabelle["bruttopraemie_jahr"]) or (
        (tabelle["bruttopraemie_monat"] * 12 - tabelle["bruttopraemie_jahr"]).abs().max() < 1e-9
    )
