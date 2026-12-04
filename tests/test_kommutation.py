import numpy as np
import pytest

from pkv_kalkulation import (
    Rechnungsgrundlagen,
    beispiel_rechnungsgrundlagen,
    berechne_kommutationswerte,
    rentenbarwert,
)


def _konstant(n: int, zins: float) -> Rechnungsgrundlagen:
    return Rechnungsgrundlagen(
        alter=np.arange(n),
        q=np.zeros(n),
        w=np.zeros(n),
        k=np.ones(n),
        grundkopfschaden=1.0,
        rechnungszins=zins,
    )


@pytest.mark.parametrize("zins", [0.0, 0.01, 0.025, 0.035])
def test_rentenbarwert_entspricht_geschlossener_formel(zins):
    n = 20
    if zins == 0:
        erwartet = n
    else:
        v = 1 / (1 + zins)
        erwartet = (1 - v**n) / (1 - v)
    assert rentenbarwert(_konstant(n, zins), 0) == pytest.approx(erwartet)


def test_lebende_fallen_monoton():
    kw = berechne_kommutationswerte(beispiel_rechnungsgrundlagen())
    assert np.all(np.diff(kw.l) <= 0)
    assert kw.l[0] == pytest.approx(100_000)


def test_N_ist_rueckwaerts_kumulierte_summe_von_D():
    kw = berechne_kommutationswerte(beispiel_rechnungsgrundlagen())
    assert kw.N[0] == pytest.approx(kw.D.sum())
    assert kw.N[-1] == pytest.approx(kw.D[-1])


def test_kommutationstabelle_als_dataframe():
    df = berechne_kommutationswerte(beispiel_rechnungsgrundlagen()).als_dataframe()
    assert list(df.columns) == ["l", "D", "N", "DK", "NK"]
    assert df.index.name == "alter"
