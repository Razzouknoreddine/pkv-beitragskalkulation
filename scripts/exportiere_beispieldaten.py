"""Exportiert die synthetischen Demo-Rechnungsgrundlagen nach data/beispiel/.

Aufruf: python scripts/exportiere_beispieldaten.py
"""

from __future__ import annotations

from pathlib import Path

from pkv_kalkulation import beispiel_rechnungsgrundlagen

PROJEKT = Path(__file__).resolve().parents[1]
ZIEL = PROJEKT / "data" / "beispiel" / "beispiel_rechnungsgrundlagen.csv"


def main() -> None:
    rg = beispiel_rechnungsgrundlagen()
    ZIEL.parent.mkdir(parents=True, exist_ok=True)
    rg.als_dataframe()[["q", "w", "k"]].to_csv(ZIEL, float_format="%.8f")
    print(f"Gespeichert: {ZIEL} ({len(rg.alter)} Alter, Quelle: {rg.quelle})")


if __name__ == "__main__":
    main()
