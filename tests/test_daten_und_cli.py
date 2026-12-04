import numpy as np
import pytest

from pkv_kalkulation import (
    Rechnungsgrundlagen,
    beispiel_rechnungsgrundlagen,
    lade_rechnungsgrundlagen,
)
from pkv_kalkulation.cli import main


def test_validierung_lueckenhafte_alter():
    with pytest.raises(ValueError, match="lückenlos"):
        Rechnungsgrundlagen(
            alter=[0, 2], q=[0, 0], w=[0, 0], k=[1, 1], grundkopfschaden=1, rechnungszins=0.01
        )


def test_validierung_hoechstrechnungszins():
    with pytest.raises(ValueError, match="KVAV"):
        beispiel_rechnungsgrundlagen(rechnungszins=0.04)
    rg = beispiel_rechnungsgrundlagen().mit(rechnungszins=0.04, pruefe_hoechstzins=False)
    assert rg.rechnungszins == 0.04


def test_validierung_wahrscheinlichkeiten():
    with pytest.raises(ValueError, match="q"):
        Rechnungsgrundlagen(alter=[0], q=[1.5], w=[0], k=[1], grundkopfschaden=1, rechnungszins=0)


def test_mit_unbekanntem_feld():
    with pytest.raises(TypeError):
        beispiel_rechnungsgrundlagen().mit(foo=1)


@pytest.mark.parametrize("format_", ["komma", "semikolon"])
def test_csv_import(tmp_path, format_):
    pfad = tmp_path / "tafel.csv"
    if format_ == "komma":
        pfad.write_text("alter,q,w,k\n0,0.01,0.0,1.0\n1,0.02,0.0,1.5\n2,1.0,0.0,2.0\n")
    else:
        pfad.write_text("Alter;q;k\n0;0,01;1,0\n1;0,02;1,5\n2;1,0;2,0\n")
    rg = lade_rechnungsgrundlagen(pfad, grundkopfschaden=100, rechnungszins=0.02)
    np.testing.assert_allclose(rg.k, [1.0, 1.5, 2.0])
    np.testing.assert_allclose(rg.w, [0, 0, 0])


def test_csv_import_fehlende_spalte(tmp_path):
    pfad = tmp_path / "tafel.csv"
    pfad.write_text("alter,q\n0,0.1\n")
    with pytest.raises(ValueError, match="fehlen"):
        lade_rechnungsgrundlagen(pfad, 1, 0.01)


def test_cli_praemie(capsys):
    assert main(["praemie", "--eintrittsalter", "30", "--rueckstellung"]) == 0
    ausgabe = capsys.readouterr().out
    assert "Nettoprämie" in ausgabe and "Alterungsrückstellung" in ausgabe


def test_cli_anpassung(capsys):
    assert main(["anpassung", "--beobachtet", "9.2", "9.6", "10.0", "--rechnungsmaessig", "9"]) == 0
    assert "Anpassung erforderlich" in capsys.readouterr().out


def test_cli_tabelle_csv(tmp_path):
    ziel = tmp_path / "tabelle.csv"
    assert main(["tabelle", "--von", "20", "--bis", "30", "--csv", str(ziel)]) == 0
    assert ziel.exists()


def test_cli_fehler_hoechstzins(capsys):
    assert main(["praemie", "--zins", "0.05"]) == 2
    assert "KVAV" in capsys.readouterr().err


def test_cli_grafiken(tmp_path):
    assert main(["grafiken", "--ausgabe", str(tmp_path)]) == 0
    assert len(list(tmp_path.glob("*.png"))) == 3


def test_validierung_q_eins_nur_im_hoechstalter():
    with pytest.raises(ValueError, match="Höchstalter"):
        Rechnungsgrundlagen(
            alter=[0, 1, 2],
            q=[0.1, 1.0, 1.0],
            w=[0, 0, 0],
            k=[1, 1, 1],
            grundkopfschaden=1,
            rechnungszins=0.01,
        )


def test_beispieldaten_hoechstalter():
    rg = beispiel_rechnungsgrundlagen()
    assert rg.omega == 108
    assert rg.q[-1] == 1.0
    assert np.all(rg.q[:-1] < 1.0)
