"""Beitragsanpassung: auslösender Faktor und neue Prämie im Bestand.

Rechtsrahmen: § 203 Abs. 2 VVG, § 155 VAG, §§ 15, 16 KVAV.

Ablauf (vereinfacht):

1. Die beobachteten Grundkopfschäden der letzten drei Beobachtungsjahre werden
   per linearer Regression auf einen Zeitpunkt **18 Monate nach Ende** des
   letzten Beobachtungszeitraums extrapoliert. Liegen die Beobachtungen in der
   Jahresmitte, sind das **2 Jahre** nach der Mitte des letzten Jahres.
2. Auslösender Faktor ``AF = G_extrapoliert / G_rechnungsmäßig``.
3. Weicht ``AF`` um mehr als den Schwellenwert von 1 ab (Leistungen: 10 %,
   Sterbewahrscheinlichkeiten: 5 %, tariflich ggf. niedriger), ist zu prüfen
   und — wenn die Abweichung nicht nur vorübergehend ist — anzupassen.
4. Neue Prämie im Bestand: Nur der nach Abzug der vorhandenen
   Alterungsrückstellung fehlende Barwert wird über die Restlaufzeit finanziert::

       P_neu = (A_neu(y) - V_alt) / ä_neu(y)      mit y = erreichtes Alter
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from .kommutation import berechne_kommutationswerte
from .rechnungsgrundlagen import Rechnungsgrundlagen

#: Schwellenwert für Versicherungsleistungen (§ 155 Abs. 3 VAG).
SCHWELLE_LEISTUNGEN: float = 0.10
#: Schwellenwert für Sterbewahrscheinlichkeiten (§ 155 Abs. 4 VAG).
SCHWELLE_STERBLICHKEIT: float = 0.05
#: Abstand der Extrapolation zur Mitte des letzten Beobachtungsjahres (in Jahren).
EXTRAPOLATIONSABSTAND: float = 2.0


@dataclass(frozen=True)
class Anpassungspruefung:
    """Ergebnis der Prüfung des auslösenden Faktors."""

    beobachtet: tuple[float, ...]
    extrapoliert: float
    rechnungsmaessig: float
    ausloesender_faktor: float
    schwellenwert: float

    @property
    def abweichung(self) -> float:
        """Relative Abweichung ``AF - 1``."""
        return self.ausloesender_faktor - 1.0

    @property
    def anpassung_erforderlich(self) -> bool:
        """``True``, wenn ``|AF - 1|`` den Schwellenwert überschreitet."""
        return abs(self.abweichung) > self.schwellenwert + 1e-12

    def __str__(self) -> str:
        status = "Anpassung erforderlich" if self.anpassung_erforderlich else "keine Anpassung"
        return (
            f"G beobachtet {list(self.beobachtet)} -> extrapoliert {self.extrapoliert:.4f}; "
            f"G rechnungsmäßig {self.rechnungsmaessig:.4f}; AF = {self.ausloesender_faktor:.4f} "
            f"(Schwelle ±{self.schwellenwert:.0%}) -> {status}"
        )


def extrapolierter_grundkopfschaden(
    beobachtet: Sequence[float],
    abstand: float = EXTRAPOLATIONSABSTAND,
) -> float:
    """Extrapoliert beobachtete Grundkopfschäden per linearer Regression.

    Args:
        beobachtet: Chronologisch geordnete Werte (mindestens zwei).
        abstand: Abstand in Jahren hinter dem letzten Beobachtungspunkt.
    """
    y = np.asarray(beobachtet, dtype=float)
    if y.size < 2:
        raise ValueError("Für die Regression werden mindestens zwei Beobachtungen benötigt.")
    t = np.arange(y.size, dtype=float)
    steigung, achsenabschnitt = np.polyfit(t, y, deg=1)
    return float(achsenabschnitt + steigung * (t[-1] + abstand))


def pruefe_beitragsanpassung(
    beobachtet: Sequence[float],
    rechnungsmaessig: float,
    schwellenwert: float = SCHWELLE_LEISTUNGEN,
    abstand: float = EXTRAPOLATIONSABSTAND,
) -> Anpassungspruefung:
    """Berechnet den auslösenden Faktor und prüft den Schwellenwert."""
    if rechnungsmaessig <= 0:
        raise ValueError("Der rechnungsmäßige Grundkopfschaden muss positiv sein.")
    extrapoliert = extrapolierter_grundkopfschaden(beobachtet, abstand)
    return Anpassungspruefung(
        beobachtet=tuple(float(b) for b in beobachtet),
        extrapoliert=extrapoliert,
        rechnungsmaessig=float(rechnungsmaessig),
        ausloesender_faktor=extrapoliert / rechnungsmaessig,
        schwellenwert=schwellenwert,
    )


def neue_nettopraemie(
    rg_neu: Rechnungsgrundlagen,
    erreichtes_alter: int,
    vorhandene_rueckstellung: float,
) -> float:
    """Neue Jahresnettoprämie eines Bestandsversicherten nach Anpassung.

    Args:
        rg_neu: Neue Rechnungsgrundlagen (z. B. höherer Grundkopfschaden).
        erreichtes_alter: Aktuelles Alter ``y`` des Versicherten.
        vorhandene_rueckstellung: Bereits aufgebaute Alterungsrückstellung ``V_alt``.
    """
    kw = berechne_kommutationswerte(rg_neu)
    i = rg_neu.index(erreichtes_alter)
    leistungsbarwert = kw.NK[i] / kw.D[i]
    rentenbarwert = kw.N[i] / kw.D[i]
    return float((leistungsbarwert - vorhandene_rueckstellung) / rentenbarwert)
