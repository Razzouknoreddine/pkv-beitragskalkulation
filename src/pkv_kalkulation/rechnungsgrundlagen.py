"""Rechnungsgrundlagen der PKV-Beitragskalkulation.

Bündelt die Größen, die nach § 2 KVAV in die Prämienkalkulation eingehen
(vereinfachte Teilmenge): Ausscheideordnung (Sterblichkeit, Storno),
Kopfschadenprofil, Grundkopfschaden und Rechnungszins.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

#: Höchstrechnungszins nach § 4 KVAV.
HOECHSTRECHNUNGSZINS: float = 0.035


@dataclass(frozen=True)
class Rechnungsgrundlagen:
    """Rechnungsgrundlagen eines Tarifs für ganzzahlige Alter ``x_min .. omega``.

    Attributes:
        alter: Aufsteigende, lückenlose ganzzahlige Alter.
        q: Einjährige Sterbewahrscheinlichkeiten ``q_x``.
        w: Einjährige Stornowahrscheinlichkeiten ``w_x``.
        k: Normiertes Kopfschadenprofil ``k_x`` (Profilwerte, dimensionslos).
        grundkopfschaden: Grundkopfschaden ``G`` in Euro; der Kopfschaden
            eines ``x``-Jährigen ist ``K_x = G * k_x``.
        rechnungszins: Rechnungszins ``r`` (z. B. ``0.025``).
        quelle: Freitext zur Herkunft der Daten (wird in Ausgaben angezeigt).
        pruefe_hoechstzins: Wenn ``True``, wird ein Rechnungszins über
            3,5 % (§ 4 KVAV) abgelehnt. Für Sensitivitätsanalysen abschaltbar.

    Das letzte Alter der Tafel ist das kalkulatorische Höchstalter ``omega``:
    Leistungen und Beiträge werden bis einschließlich ``omega`` berücksichtigt.
    """

    alter: np.ndarray
    q: np.ndarray
    w: np.ndarray
    k: np.ndarray
    grundkopfschaden: float
    rechnungszins: float
    quelle: str = "unbekannt"
    pruefe_hoechstzins: bool = field(default=True, repr=False)

    def __post_init__(self) -> None:
        for name in ("alter", "q", "w", "k"):
            object.__setattr__(self, name, np.asarray(getattr(self, name), dtype=float))

        n = len(self.alter)
        if n == 0:
            raise ValueError("Die Tafel muss mindestens ein Alter enthalten.")
        if not (len(self.q) == len(self.w) == len(self.k) == n):
            raise ValueError("alter, q, w und k müssen gleich lang sein.")
        if np.any(self.alter != np.round(self.alter)):
            raise ValueError("Alter müssen ganzzahlig sein.")
        if n > 1 and not np.all(np.diff(self.alter) == 1):
            raise ValueError("Alter müssen aufsteigend und lückenlos sein.")
        for name in ("q", "w"):
            werte = getattr(self, name)
            if np.any((werte < 0) | (werte > 1)) or np.any(np.isnan(werte)):
                raise ValueError(f"{name} muss in [0, 1] liegen.")
        if np.any(((1.0 - self.q) * (1.0 - self.w))[:-1] <= 0):
            raise ValueError(
                "q = 1 oder w = 1 ist nur im kalkulatorischen Höchstalter (letztes Alter) "
                "zulässig; die Tafel bitte dort enden lassen."
            )
        if np.any(self.k < 0) or np.any(np.isnan(self.k)):
            raise ValueError("Das Kopfschadenprofil k darf nicht negativ sein.")
        if self.grundkopfschaden <= 0:
            raise ValueError("Der Grundkopfschaden G muss positiv sein.")
        if self.rechnungszins <= -1:
            raise ValueError("Der Rechnungszins muss größer als -100 % sein.")
        if self.pruefe_hoechstzins and self.rechnungszins > HOECHSTRECHNUNGSZINS:
            raise ValueError(
                f"Rechnungszins {self.rechnungszins:.2%} überschreitet den "
                f"Höchstrechnungszins von {HOECHSTRECHNUNGSZINS:.1%} (§ 4 KVAV). "
                "Für Sensitivitätsrechnungen pruefe_hoechstzins=False setzen."
            )

    # ------------------------------------------------------------------ #
    # Eigenschaften
    # ------------------------------------------------------------------ #
    @property
    def x_min(self) -> int:
        """Kleinstes Alter der Tafel."""
        return int(self.alter[0])

    @property
    def omega(self) -> int:
        """Kalkulatorisches Höchstalter (letztes Alter der Tafel)."""
        return int(self.alter[-1])

    @property
    def v(self) -> float:
        """Abzinsungsfaktor ``v = 1 / (1 + r)``."""
        return 1.0 / (1.0 + self.rechnungszins)

    @property
    def kopfschaeden(self) -> np.ndarray:
        """Kopfschäden in Euro: ``K_x = G * k_x``."""
        return self.grundkopfschaden * self.k

    def index(self, x: int) -> int:
        """Position des Alters ``x`` in der Tafel."""
        if not self.x_min <= x <= self.omega:
            raise ValueError(f"Alter {x} liegt außerhalb der Tafel [{self.x_min}, {self.omega}].")
        return int(x - self.x_min)

    # ------------------------------------------------------------------ #
    # Varianten für Sensitivitäten und Beitragsanpassungen
    # ------------------------------------------------------------------ #
    def mit(self, **aenderungen: object) -> Rechnungsgrundlagen:
        """Kopie mit geänderten Feldern, z. B. ``rg.mit(rechnungszins=0.02)``."""
        werte = {
            "alter": self.alter,
            "q": self.q,
            "w": self.w,
            "k": self.k,
            "grundkopfschaden": self.grundkopfschaden,
            "rechnungszins": self.rechnungszins,
            "quelle": self.quelle,
            "pruefe_hoechstzins": self.pruefe_hoechstzins,
        }
        unbekannt = set(aenderungen) - set(werte)
        if unbekannt:
            raise TypeError(f"Unbekannte Felder: {sorted(unbekannt)}")
        werte.update(aenderungen)
        return Rechnungsgrundlagen(**werte)  # type: ignore[arg-type]

    def als_dataframe(self) -> pd.DataFrame:
        """Tafel als DataFrame mit den Spalten ``q``, ``w``, ``k``, ``K``."""
        return pd.DataFrame(
            {"q": self.q, "w": self.w, "k": self.k, "K": self.kopfschaeden},
            index=pd.Index(self.alter.astype(int), name="alter"),
        )
