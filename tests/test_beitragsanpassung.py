"""Referenzfall: auslösender Faktor (DGVFM-Workshop, Folie 25)."""

import pytest

from pkv_kalkulation import (
    alterungsrueckstellung,
    beispiel_rechnungsgrundlagen,
    extrapolierter_grundkopfschaden,
    nettopraemie,
    neue_nettopraemie,
    pruefe_beitragsanpassung,
)

BEOBACHTET = [9.20, 9.60, 10.00]


def test_extrapolation_folie25():
    assert extrapolierter_grundkopfschaden(BEOBACHTET) == pytest.approx(10.80)


def test_anpassung_erforderlich_folie25():
    ergebnis = pruefe_beitragsanpassung(BEOBACHTET, rechnungsmaessig=9.00)
    assert ergebnis.ausloesender_faktor == pytest.approx(1.20)
    assert ergebnis.anpassung_erforderlich


def test_keine_anpassung_folie25():
    ergebnis = pruefe_beitragsanpassung(BEOBACHTET, rechnungsmaessig=10.00)
    assert ergebnis.ausloesender_faktor == pytest.approx(1.08)
    assert not ergebnis.anpassung_erforderlich


def test_schwelle_sterblichkeit_fuenf_prozent():
    ergebnis = pruefe_beitragsanpassung(BEOBACHTET, rechnungsmaessig=10.00, schwellenwert=0.05)
    assert ergebnis.anpassung_erforderlich


def test_auch_sinkende_kopfschaeden_loesen_aus():
    ergebnis = pruefe_beitragsanpassung([10.0, 9.0, 8.0], rechnungsmaessig=10.0)
    assert ergebnis.ausloesender_faktor < 0.9
    assert ergebnis.anpassung_erforderlich


def test_mindestens_zwei_beobachtungen():
    with pytest.raises(ValueError):
        extrapolierter_grundkopfschaden([10.0])


def test_neue_praemie_ohne_aenderung_gleich_alter_praemie():
    rg = beispiel_rechnungsgrundlagen()
    v = alterungsrueckstellung(rg, 30)
    assert neue_nettopraemie(rg, 45, v.loc[45]) == pytest.approx(nettopraemie(rg, 30))


def test_vorhandene_rueckstellung_daempft_anpassung():
    rg_alt = beispiel_rechnungsgrundlagen()
    rg_neu = rg_alt.mit(grundkopfschaden=rg_alt.grundkopfschaden * 1.2)
    v = alterungsrueckstellung(rg_alt, 30).loc[50]
    p_alt = nettopraemie(rg_alt, 30)
    p_bestand = neue_nettopraemie(rg_neu, 50, v)
    p_neukunde_50 = nettopraemie(rg_neu, 50)
    assert p_alt < p_bestand < p_neukunde_50
