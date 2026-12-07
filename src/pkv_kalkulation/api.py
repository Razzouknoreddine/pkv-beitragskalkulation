"""Web-API für KI-Agenten (z. B. n8n mit Gemini oder Claude).

Die API macht die getesteten Funktionen des Pakets über HTTP erreichbar, damit
ein KI-Agent sie als Werkzeuge ("Tools") aufrufen kann. Das Sprachmodell rechnet
dann nicht selbst, sondern nutzt die versicherungsmathematisch geprüfte Logik.

Starten::

    pip install -e ".[api]"
    uvicorn pkv_kalkulation.api:app --reload

Danach: http://127.0.0.1:8000/docs (automatische Dokumentation zum Ausprobieren).
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query

from . import __version__
from .alterungsrueckstellung import alterungsrueckstellung
from .beitragsanpassung import neue_nettopraemie, pruefe_beitragsanpassung
from .daten import beispiel_rechnungsgrundlagen
from .praemie import STANDARD_ZUSCHLAEGE, bruttopraemie, nettopraemie, praemientabelle
from .rechnungsgrundlagen import Rechnungsgrundlagen

app = FastAPI(
    title="PKV-Beitragskalkulation API",
    version=__version__,
    description=(
        "Werkzeuge für einen KI-Agenten im PKV-Aktuariat: Prämie, Alterungsrückstellung "
        "und Beitragsanpassung nach Art der Lebensversicherung. "
        "Hinweis: Lernprojekt mit synthetischen Demo-Rechnungsgrundlagen."
    ),
)

ZINS = Query(0.025, ge=0.0, le=0.035, description="Rechnungszins, z. B. 0.025 für 2,5 %")
GRUNDKOPFSCHADEN = Query(2_400.0, gt=0, description="Grundkopfschaden G in Euro pro Jahr")


def _grundlagen(zins: float, grundkopfschaden: float) -> Rechnungsgrundlagen:
    try:
        return beispiel_rechnungsgrundlagen(zins, grundkopfschaden)
    except ValueError as fehler:
        raise HTTPException(status_code=422, detail=str(fehler)) from fehler


def _r(wert: float) -> float:
    return round(float(wert), 2)


@app.get("/", summary="Status")
def status() -> dict:
    """Kurzer Status, damit man sieht, dass die API läuft."""
    return {
        "name": "PKV-Beitragskalkulation API",
        "version": __version__,
        "dokumentation": "/docs",
        "werkzeuge": ["/praemie", "/alterungsrueckstellung", "/beitragsanpassung", "/tabelle"],
    }


@app.get("/praemie", summary="Netto- und Bruttoprämie für ein Eintrittsalter")
def praemie(
    eintrittsalter: int = Query(..., ge=0, le=100, description="Eintrittsalter in Jahren"),
    zins: float = ZINS,
    grundkopfschaden: float = GRUNDKOPFSCHADEN,
) -> dict:
    """Berechnet Jahres-Nettoprämie und Bruttoprämie (jährlich und monatlich)."""
    rg = _grundlagen(zins, grundkopfschaden)
    try:
        netto = nettopraemie(rg, eintrittsalter)
        brutto = bruttopraemie(rg, eintrittsalter, STANDARD_ZUSCHLAEGE)
    except ValueError as fehler:
        raise HTTPException(status_code=422, detail=str(fehler)) from fehler
    return {
        "eintrittsalter": eintrittsalter,
        "rechnungszins": zins,
        "grundkopfschaden": grundkopfschaden,
        "nettopraemie_jahr": _r(netto),
        "bruttopraemie_jahr": _r(brutto),
        "bruttopraemie_monat": _r(brutto / 12),
        "gesetzlicher_zuschlag_10_prozent": 21 <= eintrittsalter <= 60,
        "datenquelle": rg.quelle,
    }


@app.get("/alterungsrueckstellung", summary="Verlauf der Alterungsrückstellung")
def rueckstellung(
    eintrittsalter: int = Query(..., ge=0, le=100, description="Eintrittsalter in Jahren"),
    schritt: int = Query(10, ge=1, le=20, description="Abstand der ausgegebenen Alter"),
    zins: float = ZINS,
    grundkopfschaden: float = GRUNDKOPFSCHADEN,
) -> dict:
    """Alterungsrückstellung je Versichertem nach erreichtem Alter."""
    rg = _grundlagen(zins, grundkopfschaden)
    try:
        v = alterungsrueckstellung(rg, eintrittsalter)
    except ValueError as fehler:
        raise HTTPException(status_code=422, detail=str(fehler)) from fehler
    auswahl = v[(v.index - eintrittsalter) % schritt == 0]
    return {
        "eintrittsalter": eintrittsalter,
        "rueckstellung_nach_alter": {int(a): _r(w) for a, w in auswahl.items()},
        "maximum": {"alter": int(v.idxmax()), "betrag": _r(v.max())},
        "datenquelle": rg.quelle,
    }


@app.get("/beitragsanpassung", summary="Auslösenden Faktor prüfen und neue Prämie berechnen")
def beitragsanpassung(
    beobachtet: str = Query(
        ...,
        description="Beobachtete Grundkopfschäden, chronologisch, mit Komma getrennt, "
        "z. B. '2450,2520,2610'",
    ),
    rechnungsmaessig: float = Query(..., gt=0, description="Rechnungsmäßiger Grundkopfschaden"),
    schwelle: float = Query(0.10, gt=0, le=0.5, description="Schwellenwert, z. B. 0.10"),
    eintrittsalter: int | None = Query(
        None, ge=0, le=100, description="Optional: Eintrittsalter des Versicherten"
    ),
    erreichtes_alter: int | None = Query(
        None, ge=0, le=100, description="Optional: heutiges Alter des Versicherten"
    ),
    zins: float = ZINS,
) -> dict:
    """Prüft, ob eine Beitragsanpassung nötig ist (§ 155 VAG, auslösender Faktor).

    Wenn Eintritts- und erreichtes Alter angegeben sind, wird zusätzlich die neue
    Nettoprämie unter Anrechnung der vorhandenen Alterungsrückstellung berechnet.
    """
    try:
        werte = [float(t.strip()) for t in beobachtet.replace(";", ",").split(",") if t.strip()]
        pruefung = pruefe_beitragsanpassung(werte, rechnungsmaessig, schwellenwert=schwelle)
    except ValueError as fehler:
        raise HTTPException(status_code=422, detail=str(fehler)) from fehler

    ergebnis: dict = {
        "beobachtet": list(pruefung.beobachtet),
        "extrapoliert": round(pruefung.extrapoliert, 4),
        "rechnungsmaessig": pruefung.rechnungsmaessig,
        "ausloesender_faktor": round(pruefung.ausloesender_faktor, 4),
        "schwellenwert": schwelle,
        "anpassung_erforderlich": pruefung.anpassung_erforderlich,
        "text": str(pruefung),
    }

    if eintrittsalter is not None and erreichtes_alter is not None:
        if erreichtes_alter < eintrittsalter:
            raise HTTPException(422, "Erreichtes Alter muss >= Eintrittsalter sein.")
        rg_alt = _grundlagen(zins, rechnungsmaessig)
        try:
            v_alt = float(alterungsrueckstellung(rg_alt, eintrittsalter).loc[erreichtes_alter])
            alt = nettopraemie(rg_alt, eintrittsalter)
            if pruefung.anpassung_erforderlich:
                rg_neu = rg_alt.mit(
                    grundkopfschaden=rg_alt.grundkopfschaden * pruefung.ausloesender_faktor
                )
                neu = neue_nettopraemie(rg_neu, erreichtes_alter, v_alt)
            else:
                neu = alt
        except (KeyError, ValueError) as fehler:
            raise HTTPException(status_code=422, detail=str(fehler)) from fehler
        ergebnis["bestand"] = {
            "eintrittsalter": eintrittsalter,
            "erreichtes_alter": erreichtes_alter,
            "vorhandene_alterungsrueckstellung": _r(v_alt),
            "nettopraemie_alt_jahr": _r(alt),
            "nettopraemie_neu_jahr": _r(neu),
            "erhoehung_prozent": _r((neu / alt - 1) * 100),
        }
    return ergebnis


@app.get("/tabelle", summary="Prämientabelle über mehrere Eintrittsalter")
def tabelle(
    von: int = Query(20, ge=0, le=100),
    bis: int = Query(60, ge=0, le=100),
    schritt: int = Query(10, ge=1, le=20),
    zins: float = ZINS,
    grundkopfschaden: float = GRUNDKOPFSCHADEN,
) -> dict:
    """Netto- und Bruttoprämien für mehrere Eintrittsalter (gut für Vergleiche)."""
    if bis < von:
        raise HTTPException(422, "'bis' muss >= 'von' sein.")
    rg = _grundlagen(zins, grundkopfschaden)
    try:
        df = praemientabelle(rg, range(von, bis + 1, schritt))
    except ValueError as fehler:
        raise HTTPException(status_code=422, detail=str(fehler)) from fehler
    zeilen = [
        {
            "eintrittsalter": int(x),
            "nettopraemie_jahr": _r(z["nettopraemie_jahr"]),
            "bruttopraemie_jahr": _r(z["bruttopraemie_jahr"]),
            "bruttopraemie_monat": _r(z["bruttopraemie_monat"]),
        }
        for x, z in df.iterrows()
    ]
    return {"rechnungszins": zins, "grundkopfschaden": grundkopfschaden, "tabelle": zeilen}
