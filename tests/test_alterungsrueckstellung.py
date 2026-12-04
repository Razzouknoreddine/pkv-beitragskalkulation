import numpy as np
import pytest

from pkv_kalkulation import (
    Rechnungsgrundlagen,
    alterungsrueckstellung,
    alterungsrueckstellung_retrospektiv,
    beispiel_rechnungsgrundlagen,
    bestandsrueckstellung,
    hat_negative_rueckstellung,
)


@pytest.fixture
def rg():
    return beispiel_rechnungsgrundlagen()


@pytest.mark.parametrize("x", [0, 20, 35, 50, 70])
def test_rueckstellung_bei_vertragsbeginn_null(rg, x):
    assert alterungsrueckstellung(rg, x).iloc[0] == pytest.approx(0.0, abs=1e-8)


@pytest.mark.parametrize("x", [20, 35, 50])
def test_prospektiv_gleich_retrospektiv(rg, x):
    pro = alterungsrueckstellung(rg, x)
    retro = alterungsrueckstellung_retrospektiv(rg, x)
    np.testing.assert_allclose(pro.values, retro.values, rtol=1e-6, atol=1e-6)


def test_steigendes_profil_baut_positive_rueckstellung_auf(rg):
    v = alterungsrueckstellung(rg, 30)
    assert v.loc[60] > 0
    assert not hat_negative_rueckstellung(rg, 30)


def test_fallendes_profil_fuehrt_zu_negativer_rueckstellung():
    n = 30
    rg = Rechnungsgrundlagen(
        alter=np.arange(n),
        q=np.full(n, 0.01),
        w=np.zeros(n),
        k=np.linspace(3.0, 0.5, n),  # z. B. Zahntarif mit fallendem Profil
        grundkopfschaden=100.0,
        rechnungszins=0.02,
    )
    assert hat_negative_rueckstellung(rg, 0)


def test_bestandsrueckstellung_beruecksichtigt_ausscheiden(rg):
    einzel = alterungsrueckstellung(rg, 30)
    bestand = bestandsrueckstellung(rg, 30, anzahl_versicherte=1000)
    assert bestand.loc[50] < 1000 * einzel.loc[50]
