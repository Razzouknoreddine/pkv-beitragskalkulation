"""Referenzfall: Rechenbeispiel „Nettoprämie über drei Jahre“ (DGVFM-Workshop, Folie 20)."""

import pytest

from pkv_kalkulation import (
    folie20_rechnungsgrundlagen,
    leistungsbarwert,
    nettopraemie,
    rentenbarwert,
)


def test_leistungsbarwert_folie20():
    assert leistungsbarwert(folie20_rechnungsgrundlagen(), 0) == pytest.approx(1789.80, abs=0.01)


def test_beitragsbarwert_folie20():
    assert rentenbarwert(folie20_rechnungsgrundlagen(), 0) == pytest.approx(2.6490, abs=1e-4)


def test_nettopraemie_folie20():
    assert nettopraemie(folie20_rechnungsgrundlagen(), 0) == pytest.approx(675.65, abs=0.01)


@pytest.mark.parametrize(
    ("zins", "ausscheiden", "erwartet"),
    [
        (0.0, 0.0, 716.67),  # ohne Zins, ohne Ausscheiden
        (0.0, 0.10, 683.39),  # ohne Zins, mit Ausscheiden
        # Auf der Folie steht 708,45 €; exakt ergibt sich 708,85 €
        # (250 + 700 v + 1200 v²) / (1 + v + v²) mit v = 1/1,025.
        (0.025, 0.0, 708.85),
        (0.025, 0.10, 675.65),  # mit Zins, mit Ausscheiden
    ],
)
def test_vergleichstabelle_folie20(zins, ausscheiden, erwartet):
    rg = folie20_rechnungsgrundlagen(rechnungszins=zins, ausscheiden=ausscheiden)
    assert nettopraemie(rg, 0) == pytest.approx(erwartet, abs=0.01)


def test_zins_senkt_praemie_bei_steigendem_profil():
    ohne = nettopraemie(folie20_rechnungsgrundlagen(rechnungszins=0.0), 0)
    mit = nettopraemie(folie20_rechnungsgrundlagen(rechnungszins=0.025), 0)
    assert mit < ohne


def test_weniger_ausscheiden_erhoeht_praemie():
    viel = nettopraemie(folie20_rechnungsgrundlagen(ausscheiden=0.10), 0)
    wenig = nettopraemie(folie20_rechnungsgrundlagen(ausscheiden=0.0), 0)
    assert wenig > viel
