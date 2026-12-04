"""Alterungsrückstellung (prospektiv und retrospektiv).

Prospektiv, für einen Vertrag mit Eintrittsalter ``x`` nach ``t`` Jahren::

    V_x(t) = A_{x+t} - P_x * ä_{x+t}

Retrospektiv (angesammeltes Guthaben aus Beitragsüberschüssen)::

    V_x(t) = sum_{s < t} (P_x - K_{x+s}) * D_{x+s} / D_{x+t}

Unter dem Äquivalenzprinzip stimmen beide Darstellungen überein und es gilt
``V_x(0) = 0``. Bei fallenden Kopfschadenprofilen (z. B. Zahntarife) kann die
prospektive Rückstellung negativ werden — siehe :func:`hat_negative_rueckstellung`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .kommutation import berechne_kommutationswerte
from .rechnungsgrundlagen import Rechnungsgrundlagen


def alterungsrueckstellung(
    rg: Rechnungsgrundlagen,
    eintrittsalter: int,
    praemie: float | None = None,
) -> pd.Series:
    """Prospektive Alterungsrückstellung je Versichertem, indiziert nach erreichtem Alter.

    Args:
        rg: Rechnungsgrundlagen.
        eintrittsalter: Eintrittsalter ``x``.
        praemie: Jahresnettoprämie. Standard: Nettoprämie nach Äquivalenzprinzip.

    Returns:
        Serie ``V_x(t)`` für die erreichten Alter ``x .. omega``.
    """
    kw = berechne_kommutationswerte(rg)
    i = rg.index(eintrittsalter)
    if praemie is None:
        praemie = kw.NK[i] / kw.N[i]
    werte = (kw.NK[i:] - praemie * kw.N[i:]) / kw.D[i:]
    return pd.Series(
        werte,
        index=pd.Index(rg.alter[i:].astype(int), name="erreichtes_alter"),
        name=f"V_{eintrittsalter}",
    )


def alterungsrueckstellung_retrospektiv(
    rg: Rechnungsgrundlagen,
    eintrittsalter: int,
    praemie: float | None = None,
) -> pd.Series:
    """Retrospektive Alterungsrückstellung (zur Kontrolle der prospektiven Rechnung)."""
    kw = berechne_kommutationswerte(rg)
    i = rg.index(eintrittsalter)
    if praemie is None:
        praemie = kw.NK[i] / kw.N[i]
    zufluss = (praemie * kw.D[i:]) - kw.DK[i:]
    angesammelt = np.concatenate(([0.0], np.cumsum(zufluss)[:-1]))
    werte = angesammelt / kw.D[i:]
    return pd.Series(
        werte,
        index=pd.Index(rg.alter[i:].astype(int), name="erreichtes_alter"),
        name=f"V_{eintrittsalter}_retro",
    )


def bestandsrueckstellung(
    rg: Rechnungsgrundlagen,
    eintrittsalter: int,
    anzahl_versicherte: float = 1.0,
) -> pd.Series:
    """Erwartete Gesamtrückstellung eines Eintrittsjahrgangs (``V * l``).

    Berücksichtigt, dass der Bestand durch Tod und Storno schrumpft.
    """
    kw = berechne_kommutationswerte(rg)
    i = rg.index(eintrittsalter)
    v = alterungsrueckstellung(rg, eintrittsalter)
    bestand = anzahl_versicherte * kw.l[i:] / kw.l[i]
    return (v * bestand).rename(f"Bestands-AR_{eintrittsalter}")


def hat_negative_rueckstellung(
    rg: Rechnungsgrundlagen,
    eintrittsalter: int,
    toleranz: float = 1e-9,
) -> bool:
    """``True``, wenn die Alterungsrückstellung irgendwann negativ wird.

    Das ist ein Hinweis auf ein (teilweise) fallendes Kopfschadenprofil, für das
    ein besonderes Kalkulationsverfahren erforderlich ist.
    """
    return bool((alterungsrueckstellung(rg, eintrittsalter) < -toleranz).any())
