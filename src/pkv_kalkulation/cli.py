"""Kommandozeile: ``pkv-kalkulation <befehl> [optionen]``.

Beispiele::

    pkv-kalkulation praemie --eintrittsalter 30
    pkv-kalkulation tabelle --von 20 --bis 60 --schritt 5
    pkv-kalkulation anpassung --beobachtet 9.2 9.6 10.0 --rechnungsmaessig 9.0
    pkv-kalkulation grafiken --ausgabe reports/figures
    pkv-kalkulation praemie --daten data/meine_tafel.csv --grundkopfschaden 2500
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

import pandas as pd

from . import __version__
from .alterungsrueckstellung import alterungsrueckstellung
from .beitragsanpassung import pruefe_beitragsanpassung
from .daten import beispiel_rechnungsgrundlagen, lade_rechnungsgrundlagen
from .praemie import STANDARD_ZUSCHLAEGE, bruttopraemie, nettopraemie, praemientabelle
from .rechnungsgrundlagen import Rechnungsgrundlagen


def _grundlagen(args: argparse.Namespace) -> Rechnungsgrundlagen:
    if args.daten:
        return lade_rechnungsgrundlagen(args.daten, args.grundkopfschaden, args.zins)
    return beispiel_rechnungsgrundlagen(args.zins, args.grundkopfschaden)


def _euro(wert: float) -> str:
    return f"{wert:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def _cmd_praemie(args: argparse.Namespace) -> int:
    rg = _grundlagen(args)
    x = args.eintrittsalter
    print(f"Datenquelle:        {rg.quelle}")
    print(f"Rechnungszins:      {rg.rechnungszins:.2%}")
    print(f"Eintrittsalter:     {x}")
    print(f"Nettoprämie p. a.:  {_euro(nettopraemie(rg, x))}")
    brutto = bruttopraemie(rg, x, STANDARD_ZUSCHLAEGE)
    print(f"Bruttoprämie p. a.: {_euro(brutto)}  (monatlich {_euro(brutto / 12)})")
    if args.rueckstellung:
        v = alterungsrueckstellung(rg, x)
        auswahl = v[v.index % 10 == 0]
        print("\nAlterungsrückstellung je Versichertem:")
        print(auswahl.map(_euro).to_string())
    return 0


def _cmd_tabelle(args: argparse.Namespace) -> int:
    rg = _grundlagen(args)
    tabelle = praemientabelle(rg, range(args.von, args.bis + 1, args.schritt))
    with pd.option_context("display.float_format", "{:,.2f}".format, "display.width", 120):
        print(tabelle.to_string())
    if args.csv:
        tabelle.to_csv(args.csv)
        print(f"\nGespeichert: {args.csv}")
    return 0


def _cmd_anpassung(args: argparse.Namespace) -> int:
    ergebnis = pruefe_beitragsanpassung(
        args.beobachtet, args.rechnungsmaessig, schwellenwert=args.schwelle
    )
    print(ergebnis)
    return 0


def _cmd_grafiken(args: argparse.Namespace) -> int:
    from .grafiken import speichere_alle

    rg = _grundlagen(args)
    for pfad in speichere_alle(rg, args.ausgabe):
        print(f"Gespeichert: {pfad}")
    return 0


def baue_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pkv-kalkulation",
        description="Beitragskalkulation in der privaten Krankenversicherung (Lernprojekt).",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="befehl", required=True)

    gemeinsam = argparse.ArgumentParser(add_help=False)
    gemeinsam.add_argument(
        "--zins", type=float, default=0.025, help="Rechnungszins (Standard 0.025)"
    )
    gemeinsam.add_argument(
        "--grundkopfschaden",
        type=float,
        default=2_400.0,
        help="Grundkopfschaden G in Euro (Standard 2400)",
    )
    gemeinsam.add_argument("--daten", help="CSV mit Spalten alter,q,w,k (sonst Demo-Daten)")

    p = sub.add_parser("praemie", parents=[gemeinsam], help="Prämie für ein Eintrittsalter")
    p.add_argument("--eintrittsalter", type=int, default=30)
    p.add_argument("--rueckstellung", action="store_true", help="Alterungsrückstellung ausgeben")
    p.set_defaults(func=_cmd_praemie)

    t = sub.add_parser("tabelle", parents=[gemeinsam], help="Prämientabelle")
    t.add_argument("--von", type=int, default=20)
    t.add_argument("--bis", type=int, default=65)
    t.add_argument("--schritt", type=int, default=5)
    t.add_argument("--csv", help="Tabelle zusätzlich als CSV speichern")
    t.set_defaults(func=_cmd_tabelle)

    a = sub.add_parser("anpassung", help="Auslösenden Faktor prüfen")
    a.add_argument(
        "--beobachtet",
        type=float,
        nargs="+",
        required=True,
        help="Beobachtete Grundkopfschäden (chronologisch)",
    )
    a.add_argument("--rechnungsmaessig", type=float, required=True)
    a.add_argument("--schwelle", type=float, default=0.10)
    a.set_defaults(func=_cmd_anpassung)

    g = sub.add_parser("grafiken", parents=[gemeinsam], help="Standardgrafiken erzeugen")
    g.add_argument("--ausgabe", default="reports/figures")
    g.set_defaults(func=_cmd_grafiken)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = baue_parser().parse_args(argv)
    try:
        return int(args.func(args))
    except (ValueError, FileNotFoundError) as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
