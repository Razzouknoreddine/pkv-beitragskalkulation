"""Laden und Erzeugen von Rechnungsgrundlagen.

* :func:`lade_rechnungsgrundlagen` liest eine CSV-Datei im Projektschema
  (siehe ``data/README.md``), z. B. aus BaFin-/PKV-Verbandsdaten aufbereitet.
* :func:`beispiel_rechnungsgrundlagen` erzeugt **synthetische** Demo-Daten,
  damit das Projekt ohne externe Downloads lauffähig ist.
* :func:`folie20_rechnungsgrundlagen` bildet das Rechenbeispiel des
  DGVFM-Workshops nach (Referenzfall der Tests).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .rechnungsgrundlagen import Rechnungsgrundlagen

PFLICHTSPALTEN = ("alter", "q", "k")
QUELLE_SYNTHETISCH = "synthetisch (Demo) – keine BaFin-/PKV-Verbandsdaten"


def lade_rechnungsgrundlagen(
    pfad: str | Path,
    grundkopfschaden: float,
    rechnungszins: float,
    quelle: str | None = None,
) -> Rechnungsgrundlagen:
    """Liest Rechnungsgrundlagen aus einer CSV-Datei.

    Erwartete Spalten: ``alter``, ``q``, ``k`` und optional ``w`` (Storno,
    Standard 0). Trennzeichen ``,`` oder ``;`` und Dezimalkomma werden erkannt.
    """
    pfad = Path(pfad)
    roh = pfad.read_text(encoding="utf-8-sig")
    trenner = ";" if roh.count(";") > roh.count(",") else ","
    dezimal = "," if trenner == ";" else "."
    df = pd.read_csv(pfad, sep=trenner, decimal=dezimal, encoding="utf-8-sig")
    df.columns = [str(c).strip().lower() for c in df.columns]

    fehlend = [s for s in PFLICHTSPALTEN if s not in df.columns]
    if fehlend:
        raise ValueError(f"{pfad.name}: Spalten fehlen: {fehlend}")
    if "w" not in df.columns:
        df["w"] = 0.0
    df = df.sort_values("alter")

    return Rechnungsgrundlagen(
        alter=df["alter"].to_numpy(),
        q=df["q"].to_numpy(),
        w=df["w"].to_numpy(),
        k=df["k"].to_numpy(),
        grundkopfschaden=grundkopfschaden,
        rechnungszins=rechnungszins,
        quelle=quelle or str(pfad),
    )


def beispiel_rechnungsgrundlagen(
    rechnungszins: float = 0.025,
    grundkopfschaden: float = 2_400.0,
    x_min: int = 0,
    omega: int | None = None,
) -> Rechnungsgrundlagen:
    """Synthetische, plausibel geformte Rechnungsgrundlagen (Unisex).

    * Sterblichkeit: Gompertz–Makeham ``q_x = a + b * c^x``, ``q_omega = 1``;
      ``omega`` standardmäßig das letzte Alter mit ``q_x < 1`` (108)
    * Storno: 8 % im Alter 20, linear fallend bis 0 % im Alter 60
      (vereinfacht altersabhängig statt dauerabhängig)
    * Kopfschadenprofil: Kinderbuckel, danach exponentieller Anstieg
      (~3,5 % p. a.), normiert auf ``k_40 = 1``

    Die Werte dienen nur der Demonstration und sind **keine** amtlichen Tafeln.
    """
    if omega is None:
        # Höchstalter: letztes Alter, in dem die Gompertz-Makeham-Formel noch q < 1 liefert
        omega = int(np.floor(np.log((1 - 0.0002) / 0.000_02) / np.log(1.105)))
    alter = np.arange(x_min, omega + 1)

    q = np.minimum(0.0002 + 0.000_02 * 1.105**alter, 1.0)
    q[-1] = 1.0

    w = np.where(alter < 20, 0.03, np.clip(0.08 * (1 - (alter - 20) / 40), 0.0, None))

    k = np.exp(0.035 * (alter - 40)) + 0.25 * np.exp(-alter / 4)
    k = np.minimum(k, np.exp(0.035 * (95 - 40)))  # Plateau im hohen Alter
    k = k / k[np.searchsorted(alter, 40)] if x_min <= 40 <= omega else k

    return Rechnungsgrundlagen(
        alter=alter,
        q=q,
        w=w,
        k=k,
        grundkopfschaden=grundkopfschaden,
        rechnungszins=rechnungszins,
        quelle=QUELLE_SYNTHETISCH,
    )


def folie20_rechnungsgrundlagen(
    rechnungszins: float = 0.025,
    ausscheiden: float = 0.10,
) -> Rechnungsgrundlagen:
    """Rechenbeispiel „Nettoprämie über drei Jahre“ (DGVFM-Workshop, Folie 20).

    Kopfschäden 250 €, 700 €, 1.200 €; Ausscheidewahrscheinlichkeit 10 % p. a.;
    Rechnungszins 2,5 %. Erwartete Nettoprämie: 675,65 €.
    """
    return Rechnungsgrundlagen(
        alter=np.array([0, 1, 2]),
        q=np.full(3, ausscheiden),
        w=np.zeros(3),
        k=np.array([250.0, 700.0, 1200.0]),
        grundkopfschaden=1.0,
        rechnungszins=rechnungszins,
        quelle="DGVFM-Workshop, Folie 20",
    )
