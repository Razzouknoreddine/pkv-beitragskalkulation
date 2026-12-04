"""Standardgrafiken zur Beitragskalkulation (matplotlib)."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from .alterungsrueckstellung import alterungsrueckstellung
from .praemie import nettopraemie
from .rechnungsgrundlagen import Rechnungsgrundlagen

FARBEN = {"blau": "#1f4e79", "orange": "#d9822b", "gruen": "#3a7d44", "grau": "#6b6b6b"}
_EURO = FuncFormatter(lambda v, _: f"{v:,.0f} €".replace(",", "."))


def _stil(ax: plt.Axes, titel: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(titel, loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)


def _quelle(fig: Figure, rg: Rechnungsgrundlagen) -> None:
    fig.text(0.01, 0.01, f"Datenquelle: {rg.quelle}", fontsize=7, color=FARBEN["grau"])


def beitrag_vs_kopfschaden(rg: Rechnungsgrundlagen, eintrittsalter: int = 30) -> Figure:
    """Konstanter Beitrag gegenüber altersabhängigem Kopfschaden (Aufbau-/Entnahmephase)."""
    i = rg.index(eintrittsalter)
    alter = rg.alter[i:]
    kopfschaden = rg.kopfschaeden[i:]
    praemie = nettopraemie(rg, eintrittsalter)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(alter, kopfschaden, color=FARBEN["orange"], lw=2, label="Kopfschaden $K_x$")
    ax.axhline(praemie, color=FARBEN["blau"], lw=2, label=f"Nettoprämie $P_{{{eintrittsalter}}}$")
    ax.fill_between(
        alter,
        kopfschaden,
        praemie,
        where=kopfschaden < praemie,
        color=FARBEN["blau"],
        alpha=0.15,
        label="Aufbau der AR",
    )
    ax.fill_between(
        alter,
        kopfschaden,
        praemie,
        where=kopfschaden >= praemie,
        color=FARBEN["orange"],
        alpha=0.15,
        label="Entnahme aus der AR",
    )
    ax.yaxis.set_major_formatter(_EURO)
    _stil(
        ax,
        f"Konstanter Beitrag durch Alterungsrückstellung (Eintrittsalter {eintrittsalter})",
        "Alter",
        "Euro pro Jahr",
    )
    ax.legend(frameon=False)
    _quelle(fig, rg)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


def rueckstellungsverlauf(
    rg: Rechnungsgrundlagen, eintrittsalter: Sequence[int] = (20, 30, 40, 50)
) -> Figure:
    """Verlauf der Alterungsrückstellung je Versichertem für mehrere Eintrittsalter."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    farben = plt.cm.viridis_r(
        [0.15 + 0.7 * j / max(len(eintrittsalter) - 1, 1) for j in range(len(eintrittsalter))]
    )
    for x, farbe in zip(eintrittsalter, farben, strict=True):
        v = alterungsrueckstellung(rg, x)
        ax.plot(v.index, v.values, lw=2, color=farbe, label=f"Eintrittsalter {x}")
    ax.yaxis.set_major_formatter(_EURO)
    _stil(ax, "Alterungsrückstellung je Versichertem", "Erreichtes Alter", "Rückstellung")
    ax.legend(frameon=False)
    _quelle(fig, rg)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


def zinssensitivitaet(
    rg: Rechnungsgrundlagen,
    zinssaetze: Sequence[float] = (0.0, 0.01, 0.02, 0.025, 0.03, 0.035),
    eintrittsalter: Sequence[int] = tuple(range(20, 66, 5)),
) -> Figure:
    """Nettoprämie nach Eintrittsalter für verschiedene Rechnungszinsen."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    farben = plt.cm.Blues(
        [0.35 + 0.6 * j / max(len(zinssaetze) - 1, 1) for j in range(len(zinssaetze))]
    )
    for r, farbe in zip(zinssaetze, farben, strict=True):
        rg_r = rg.mit(rechnungszins=r, pruefe_hoechstzins=False)
        werte = [nettopraemie(rg_r, x) for x in eintrittsalter]
        ax.plot(
            list(eintrittsalter), werte, marker="o", ms=3, lw=2, color=farbe, label=f"r = {r:.1%}"
        )
    ax.yaxis.set_major_formatter(_EURO)
    _stil(
        ax,
        "Sensitivität der Nettoprämie gegenüber dem Rechnungszins",
        "Eintrittsalter",
        "Nettoprämie p. a.",
    )
    ax.legend(frameon=False, ncol=2)
    _quelle(fig, rg)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


def speichere_alle(rg: Rechnungsgrundlagen, ordner: str | Path) -> list[Path]:
    """Erzeugt alle Standardgrafiken als PNG im angegebenen Ordner."""
    ordner = Path(ordner)
    ordner.mkdir(parents=True, exist_ok=True)
    grafiken = {
        "beitrag_vs_kopfschaden.png": beitrag_vs_kopfschaden(rg),
        "alterungsrueckstellung.png": rueckstellungsverlauf(rg),
        "zinssensitivitaet.png": zinssensitivitaet(rg),
    }
    pfade = []
    for name, fig in grafiken.items():
        pfad = ordner / name
        fig.savefig(pfad, dpi=150)
        plt.close(fig)
        pfade.append(pfad)
    return pfade
