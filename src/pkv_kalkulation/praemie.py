"""Netto- und Bruttoprämie nach dem Äquivalenzprinzip.

Äquivalenzprinzip im Neugeschäft (Eintrittsalter ``x``)::

    P_x * ä_x = A_x        =>   P_x = A_x / ä_x = G * p_x

mit der normierten Nettoprämie ``p_x = sum D_y k_y / sum D_y``.

Bruttoprämie (vereinfachtes, gezillmertes Modell)::

    B * (1 - beta - gamma) - alpha * B / ä_x = P_x + delta
    =>  B = (P_x + delta) / (1 - beta - gamma - alpha / ä_x)

* ``alpha``  einmalige Abschlusskosten als Vielfaches der Jahresbruttoprämie
             (Zillmerung über die Beitragszahlungsdauer verteilt)
* ``beta``   laufende Verwaltungskosten (Anteil der Bruttoprämie)
* ``gamma``  sonstige relative Zuschläge, z. B. Sicherheitszuschlag (§ 7 KVAV)
* ``delta``  absolute Zuschläge in Euro p. a. (§ 8 KVAV)

Anschließend wird optional der gesetzliche Beitragszuschlag von 10 %
nach § 149 VAG aufgeschlagen (vereinfacht: für Eintrittsalter 21 bis 60).
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

import pandas as pd

from .kommutation import berechne_kommutationswerte
from .rechnungsgrundlagen import Rechnungsgrundlagen


@dataclass(frozen=True)
class Kostenzuschlaege:
    """Kosten- und Zuschlagsparameter der Bruttoprämie."""

    alpha: float = 0.0
    beta: float = 0.0
    gamma: float = 0.0
    delta: float = 0.0
    gesetzlicher_zuschlag: float = 0.0

    def __post_init__(self) -> None:
        for name in ("alpha", "beta", "gamma", "delta", "gesetzlicher_zuschlag"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} darf nicht negativ sein.")


#: Praxisnahe, aber **illustrative** Standardparameter.
STANDARD_ZUSCHLAEGE = Kostenzuschlaege(
    alpha=0.6,  # 60 % einer Jahresbruttoprämie Abschlusskosten
    beta=0.03,  # 3 % Verwaltungskosten
    gamma=0.10,  # 10 % Sicherheits- und sonstige Zuschläge
    delta=0.0,
    gesetzlicher_zuschlag=0.10,  # § 149 VAG
)


def normierte_nettopraemie(rg: Rechnungsgrundlagen, x: int) -> float:
    """Normierte Nettoprämie ``p_x`` (Nettoprämie je 1 € Grundkopfschaden)."""
    kw = berechne_kommutationswerte(rg)
    i = rg.index(x)
    return float((kw.DK[i:].sum() / rg.grundkopfschaden) / kw.N[i])


def nettopraemie(rg: Rechnungsgrundlagen, x: int) -> float:
    """Jahresnettoprämie ``P_x = A_x / ä_x`` für Eintrittsalter ``x`` (in Euro)."""
    kw = berechne_kommutationswerte(rg)
    i = rg.index(x)
    return float(kw.NK[i] / kw.N[i])


def bruttopraemie(
    rg: Rechnungsgrundlagen,
    x: int,
    zuschlaege: Kostenzuschlaege = STANDARD_ZUSCHLAEGE,
) -> float:
    """Jahresbruttoprämie für Eintrittsalter ``x`` (in Euro)."""
    kw = berechne_kommutationswerte(rg)
    i = rg.index(x)
    netto = kw.NK[i] / kw.N[i]
    rbw = kw.N[i] / kw.D[i]

    nenner = 1.0 - zuschlaege.beta - zuschlaege.gamma - zuschlaege.alpha / rbw
    if nenner <= 0:
        raise ValueError(
            "Kostenzuschläge sind zu hoch: der Nenner der Bruttoprämie ist <= 0 "
            f"(Eintrittsalter {x}, ä_x = {rbw:.3f})."
        )
    brutto = (netto + zuschlaege.delta) / nenner
    if 21 <= x <= 60:
        brutto *= 1.0 + zuschlaege.gesetzlicher_zuschlag
    return float(brutto)


def praemientabelle(
    rg: Rechnungsgrundlagen,
    eintrittsalter: Iterable[int],
    zuschlaege: Kostenzuschlaege = STANDARD_ZUSCHLAEGE,
) -> pd.DataFrame:
    """Prämientabelle über mehrere Eintrittsalter.

    Spalten: Rentenbarwert ``ä_x``, Leistungsbarwert ``A_x``, normierte
    Nettoprämie ``p_x``, Nettoprämie und Bruttoprämie p. a. und monatlich.
    """
    kw = berechne_kommutationswerte(rg)
    zeilen = []
    for x in eintrittsalter:
        i = rg.index(x)
        netto = kw.NK[i] / kw.N[i]
        brutto = bruttopraemie(rg, x, zuschlaege)
        zeilen.append(
            {
                "eintrittsalter": x,
                "ä_x": kw.N[i] / kw.D[i],
                "A_x": kw.NK[i] / kw.D[i],
                "p_x": netto / rg.grundkopfschaden,
                "nettopraemie_jahr": netto,
                "bruttopraemie_jahr": brutto,
                "bruttopraemie_monat": brutto / 12.0,
            }
        )
    return pd.DataFrame(zeilen).set_index("eintrittsalter")
