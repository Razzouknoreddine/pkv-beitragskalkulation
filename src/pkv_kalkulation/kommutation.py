"""Kommutationswerte nach dem Modell „Art der Lebensversicherung“.

Notation (jährliche, vorschüssige Zahlweise):

* ``l_x``   Lebende im Bestand (Ausscheiden durch Tod **und** Storno)
* ``D_x``   diskontierte Lebende ``l_x * v^x``
* ``N_x``   ``sum_{y >= x} D_y``
* ``DK_x``  ``D_x * K_x`` (diskontierte erwartete Leistung)
* ``NK_x``  ``sum_{y >= x} DK_y``

Damit gilt für einen ``x``-Jährigen:

* Rentenbarwert (Beitragsbarwert je 1 €):  ``ä_x = N_x / D_x``
* Leistungsbarwert:                        ``A_x = NK_x / D_x``

Hinweis: ``v`` wird ab ``x_min`` potenziert (``v^(x - x_min)``), um
Unterlauf zu vermeiden. Alle Barwerte sind Quotienten und davon unabhängig.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .rechnungsgrundlagen import Rechnungsgrundlagen

#: Startwert der Ausscheideordnung.
RADIX: float = 100_000.0


@dataclass(frozen=True)
class Kommutationswerte:
    """Kommutationswerte einer Tafel (alle Arrays gleich lang wie ``alter``)."""

    alter: np.ndarray
    l: np.ndarray  # noqa: E741 - aktuarielle Standardnotation
    D: np.ndarray
    N: np.ndarray
    DK: np.ndarray
    NK: np.ndarray

    def als_dataframe(self) -> pd.DataFrame:
        """Kommutationstabelle als DataFrame."""
        return pd.DataFrame(
            {"l": self.l, "D": self.D, "N": self.N, "DK": self.DK, "NK": self.NK},
            index=pd.Index(self.alter.astype(int), name="alter"),
        )


def _rueckwaerts_kumuliert(werte: np.ndarray) -> np.ndarray:
    """``out[i] = sum(werte[i:])``."""
    return np.cumsum(werte[::-1])[::-1]


def berechne_kommutationswerte(rg: Rechnungsgrundlagen) -> Kommutationswerte:
    """Berechnet die Kommutationswerte für die gegebenen Rechnungsgrundlagen.

    Ausscheiden erfolgt am Jahresende; Tod und Storno werden als unabhängig
    angenommen: ``l_{x+1} = l_x * (1 - q_x) * (1 - w_x)``.
    """
    verbleib = (1.0 - rg.q) * (1.0 - rg.w)
    l = np.empty_like(rg.q)  # noqa: E741
    l[0] = RADIX
    if len(l) > 1:
        l[1:] = RADIX * np.cumprod(verbleib[:-1])

    diskont = rg.v ** (rg.alter - rg.x_min)
    D = l * diskont
    DK = D * rg.kopfschaeden
    return Kommutationswerte(
        alter=rg.alter,
        l=l,
        D=D,
        N=_rueckwaerts_kumuliert(D),
        DK=DK,
        NK=_rueckwaerts_kumuliert(DK),
    )


def rentenbarwert(rg: Rechnungsgrundlagen, x: int) -> float:
    """Barwert ``ä_x`` einer vorschüssigen Beitragszahlung von 1 € p. a. bis ``omega``."""
    kw = berechne_kommutationswerte(rg)
    i = rg.index(x)
    return float(kw.N[i] / kw.D[i])


def leistungsbarwert(rg: Rechnungsgrundlagen, x: int) -> float:
    """Barwert ``A_x`` der erwarteten Leistungen eines ``x``-Jährigen bis ``omega``."""
    kw = berechne_kommutationswerte(rg)
    i = rg.index(x)
    return float(kw.NK[i] / kw.D[i])
