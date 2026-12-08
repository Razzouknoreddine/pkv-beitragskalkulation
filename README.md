# pkv-beitragskalkulation

[![CI](https://github.com/Razzouknoreddine/pkv-beitragskalkulation/actions/workflows/ci.yml/badge.svg)](https://github.com/Razzouknoreddine/pkv-beitragskalkulation/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)
![Lizenz](https://img.shields.io/badge/lizenz-MIT-green)
![Code-Stil](https://img.shields.io/badge/code%20style-ruff-261230)

**Beitragskalkulation in der privaten Krankenversicherung (PKV) nach Art der Lebensversicherung**:
Äquivalenzprinzip, Alterungsrückstellung und Beitragsanpassung, als getestetes Python-Paket mit
Kommandozeile, Grafiken und Notebook.

> Lernprojekt zur Versicherungsmathematik. Die mitgelieferten Demo-Daten sind **synthetisch**.
> Für echte deutsche Rechnungsgrundlagen (BaFin-Wahrscheinlichkeitstafeln, PKV-Sterbetafel) siehe
> [`data/README.md`](data/README.md).

<p align="center">
  <img src="docs/img/beitrag_vs_kopfschaden.png" width="720" alt="Konstanter Beitrag und steigender Kopfschaden">
</p>

---

## Inhalt

- [Motivation](#motivation)
- [Funktionsumfang](#funktionsumfang)
- [Schnellstart](#schnellstart)
- [Verwendung als Bibliothek](#verwendung-als-bibliothek)
- [Kommandozeile](#kommandozeile)
- [KI-Agent: PKV-Aktuar-Assistent](#ki-agent-pkv-aktuar-assistent)
- [Methodik in Kürze](#methodik-in-kürze)
- [Validierung](#validierung)
- [Ergebnisse](#ergebnisse)
- [Projektstruktur](#projektstruktur)
- [Grenzen des Modells](#grenzen-des-modells)
- [Literatur](#literatur)

## Motivation

In der substitutiven PKV soll der Beitrag eines Versicherten über das ganze Leben möglichst
konstant bleiben, obwohl die Krankheitskosten mit dem Alter stark steigen. Dazu zahlt man in
jungen Jahren mehr, als man kostet. Der Überschuss fließt in die **Alterungsrückstellung** und
wird im Alter wieder entnommen. Dieses Projekt rechnet die Mechanik von Grund auf nach, so wie sie
im Aktuariat eines Krankenversicherers verwendet wird.

## Funktionsumfang

| Modul | Inhalt |
|---|---|
| `rechnungsgrundlagen` | Validierte Rechnungsgrundlagen (q<sub>x</sub>, w<sub>x</sub>, k<sub>x</sub>, G, r) inkl. Prüfung des Höchstrechnungszinses (§ 4 KVAV) |
| `kommutation` | Kommutationswerte l<sub>x</sub>, D<sub>x</sub>, N<sub>x</sub>; Renten- und Leistungsbarwerte |
| `praemie` | Netto- und Bruttoprämie (Zillmerung, Kosten, Sicherheitszuschlag, 10 %-Zuschlag nach § 149 VAG), Prämientabellen |
| `alterungsrueckstellung` | Prospektive und retrospektive Alterungsrückstellung, Bestandsrückstellung, Erkennung negativer Rückstellungen |
| `beitragsanpassung` | Auslösender Faktor per Regression und Extrapolation, Schwellenwertprüfung, neue Prämie im Bestand unter Anrechnung der Alterungsrückstellung |
| `daten` | CSV-Import (`,`/`;`, Dezimalpunkt oder -komma), synthetische Demo-Tafeln, Referenzbeispiel |
| `grafiken` | Standardgrafiken (Beitrag vs. Kopfschaden, AR-Verlauf, Zinssensitivität) |
| `cli` | Kommandozeile `pkv-kalkulation` |
| `api` | Web-API (FastAPI) als Werkzeuge für KI-Agenten |

## Schnellstart

```bash
git clone https://github.com/Razzouknoreddine/pkv-beitragskalkulation.git
cd pkv-beitragskalkulation
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

pytest                       # Tests ausführen
pkv-kalkulation praemie --eintrittsalter 30 --rueckstellung
```

Oder mit `make`: `make install`, `make test`, `make lint`, `make grafiken`.

## Verwendung als Bibliothek

```python
from pkv_kalkulation import (
    beispiel_rechnungsgrundlagen,
    nettopraemie,
    bruttopraemie,
    alterungsrueckstellung,
    pruefe_beitragsanpassung,
    neue_nettopraemie,
)

rg = beispiel_rechnungsgrundlagen(rechnungszins=0.025, grundkopfschaden=2_400)

nettopraemie(rg, 30)  # Jahresnettoprämie für Eintrittsalter 30
bruttopraemie(rg, 30)  # inkl. Kosten und gesetzlichem Zuschlag
v = alterungsrueckstellung(rg, 30)  # pd.Series nach erreichtem Alter

# Beitragsanpassung: Leistungen steigen, AF > 1,10
pruefung = pruefe_beitragsanpassung([9.2, 9.6, 10.0], rechnungsmaessig=9.0)
print(pruefung)  # AF = 1.2000 -> Anpassung erforderlich

rg_neu = rg.mit(grundkopfschaden=rg.grundkopfschaden * pruefung.ausloesender_faktor)
neue_nettopraemie(rg_neu, erreichtes_alter=50, vorhandene_rueckstellung=v.loc[50])
```

Eigene Tafeln laden (z. B. aus BaFin-Daten aufbereitet):

```python
from pkv_kalkulation import lade_rechnungsgrundlagen

rg = lade_rechnungsgrundlagen("data/meine_tafel.csv", grundkopfschaden=2_500, rechnungszins=0.025)
```

## Kommandozeile

```text
$ pkv-kalkulation praemie --eintrittsalter 30
Datenquelle:        synthetisch (Demo) – keine BaFin-/PKV-Verbandsdaten
Rechnungszins:      2.50%
Eintrittsalter:     30
Nettoprämie p. a.:  3.410,06 €
Bruttoprämie p. a.: 4.510,57 €  (monatlich 375,88 €)

$ pkv-kalkulation anpassung --beobachtet 9.2 9.6 10.0 --rechnungsmaessig 9.0
G beobachtet [9.2, 9.6, 10.0] -> extrapoliert 10.8000; G rechnungsmäßig 9.0000;
AF = 1.2000 (Schwelle ±10%) -> Anpassung erforderlich

$ pkv-kalkulation tabelle --von 20 --bis 60 --schritt 10 --csv praemien.csv
$ pkv-kalkulation grafiken --ausgabe reports/figures
```

## KI-Agent: PKV-Aktuar-Assistent

Das Paket ist nicht nur Bibliothek und Kommandozeile, sondern auch das **Rechenwerkzeug eines
KI-Agenten**. Ein Sprachmodell (Google Gemini) versteht die Frage in normaler Sprache, rechnet
aber **nicht selbst**: Es ruft die getestete Kalkulationslogik dieses Repos über eine Web-API auf.
So bleiben die Zahlen versicherungsmathematisch korrekt und nachvollziehbar.

```mermaid
flowchart LR
    U["Nutzer:in<br/>(Chat)"] --> A["n8n AI Agent<br/>Gemini + Memory"]
    A -- "HTTP-Tool<br/>praemie_berechnen" --> API["Web-API (FastAPI)<br/>auf Render.com"]
    API --> P["pkv_kalkulation<br/>(dieses Repo, getestet)"]
    P --> API --> A --> U
    GH["GitHub<br/>Push auf main"] -. "Auto-Deploy" .-> API
    GH -. "CI: Tests + Lint" .-> GH
```

**Live-API:** <https://pkv-beitragskalkulation.onrender.com>
(interaktive Doku unter [`/docs`](https://pkv-beitragskalkulation.onrender.com/docs);
kostenloser Server, die erste Anfrage kann bis zu einer Minute dauern)

### Beispiel

> **Frage im Chat:** „Wie hoch ist der Monatsbeitrag für jemanden, der mit 30 eintritt?"
>
> **Agent** ruft `GET /praemie?eintrittsalter=30` auf und antwortet:
> „Die Bruttoprämie beträgt 375,88 € im Monat (Nettoprämie 3.410,06 € im Jahr)."

### Werkzeuge der API

| Werkzeug | Aufruf | Antwort (Auszug) |
|---|---|---|
| Prämie | `GET /praemie?eintrittsalter=30` | `nettopraemie_jahr`, `bruttopraemie_monat` |
| Alterungsrückstellung | `GET /alterungsrueckstellung?eintrittsalter=30` | Rückstellung je erreichtem Alter |
| Beitragsanpassung | `GET /beitragsanpassung?beobachtet=2450,2520,2610&rechnungsmaessig=2400&eintrittsalter=30&erreichtes_alter=50` | auslösender Faktor, Anpassung ja/nein, neue Prämie im Bestand |
| Prämientabelle | `GET /tabelle?von=20&bis=60&schritt=10` | Prämien je Eintrittsalter |

Alle Parameter werden geprüft (z. B. Rechnungszins höchstens 3,5 % nach § 4 KVAV);
ungültige Eingaben liefern HTTP 422 mit einer verständlichen Fehlermeldung.

### Selbst ausführen

```bash
pip install -e ".[api]"
uvicorn pkv_kalkulation.api:app --reload   # http://127.0.0.1:8000/docs
```

**Hosting:** `render.yaml` ist ein Blueprint für [Render.com](https://render.com)
(Build: `pip install -r requirements.txt`, Start:
`uvicorn pkv_kalkulation.api:app --host 0.0.0.0 --port $PORT`).

**n8n-Agent:** Der Workflow liegt im Ordner [`n8n/`](n8n/). In n8n importieren
(*Import from File*), eigene Gemini-Zugangsdaten eintragen, fertig.

### Technik

Python · pandas/NumPy · FastAPI · pytest (CI auf GitHub Actions, Python 3.10–3.13) ·
Render.com · n8n · Google Gemini

## Methodik in Kürze

Ausführlich mit Herleitungen: [`docs/methodik.md`](docs/methodik.md).

**Äquivalenzprinzip.** Im Neugeschäft ist der Barwert der Beiträge gleich dem Barwert der Leistungen:

$$
P_x \sum_{k=0}^{\omega-x} {}_kp_x\, v^k \;=\; \sum_{k=0}^{\omega-x} {}_kp_x\, v^k\, K_{x+k}
\quad\Longrightarrow\quad
P_x = G\cdot\frac{\sum_{y\ge x} D_y\, k_y}{\sum_{y\ge x} D_y}
$$

mit $D_y = l_y v^y$, $l_{y+1} = l_y (1-q_y)(1-w_y)$ und $K_y = G\, k_y$.

**Alterungsrückstellung** (prospektiv):
$\;V_x(t) = A_{x+t} - P_x\, \ddot a_{x+t}$, wobei $V_x(0)=0$.

**Beitragsanpassung.** Der auslösende Faktor ist $AF = \bar G / G^{\text{rm}}$. $\bar G$ ist der per
linearer Regression auf 18 Monate nach Beobachtungsende extrapolierte Grundkopfschaden. Bei
$|AF-1| > 10\,\%$ (Leistungen) bzw. $5\,\%$ (Sterblichkeit) wird geprüft und angepasst. Im
Bestand wird nur finanziert, was nach Anrechnung der vorhandenen Rückstellung noch fehlt:

$$
P^{\text{neu}} = \frac{A^{\text{neu}}_{y} - V^{\text{alt}}}{\ddot a^{\text{neu}}_{y}}
$$

## Validierung

Die Implementierung wird gegen veröffentlichte Rechenbeispiele und gegen mathematische
Identitäten getestet (`pytest`, 59 Tests):

| Test | Erwartung | Ergebnis |
|---|---|---|
| Nettoprämie, 3 Jahre, r = 2,5 %, 10 % Ausscheiden | 675,65 € | ✅ 675,65 € |
| ohne Zins / ohne Ausscheiden | 716,67 € | ✅ |
| ohne Zins / mit Ausscheiden | 683,39 € | ✅ |
| mit Zins / ohne Ausscheiden | 708,45 € (Folie) | ⚠️ exakt **708,85 €**, Druckfehler in der Vorlage |
| Auslösender Faktor, G = 9,2 / 9,6 / 10,0 | Ḡ = 10,80; AF = 1,20 bzw. 1,08 | ✅ |
| Prospektive = retrospektive Rückstellung | Identität | ✅ |
| $V_x(0) = 0$, Rentenbarwert = geschlossene Formel | Identität | ✅ |
| Negative Rückstellung bei fallendem Profil (Zahntarif) | erkannt | ✅ |

Referenz der Rechenbeispiele: DGVFM-Workshop für Nachwuchsmathematiker\*innen
„Wie entsteht ein Beitrag in der PKV?“.

## Ergebnisse

<p align="center">
  <img src="docs/img/alterungsrueckstellung.png" width="49%" alt="Verlauf der Alterungsrückstellung">
  <img src="docs/img/zinssensitivitaet.png" width="49%" alt="Zinssensitivität der Nettoprämie">
</p>

* Je früher der Eintritt, desto länger die Aufbauphase und desto höher die maximale Rückstellung.
* Ein höherer Rechnungszins senkt die Prämie, weil die späten, hohen Leistungen stärker abgezinst werden.
* Bei einer Beitragsanpassung zahlt ein Bestandskunde weniger als ein Neukunde gleichen Alters, weil
  seine angesparte Alterungsrückstellung angerechnet wird.

Interaktiv nachvollziehbar im Notebook [`notebooks/01_beitragskalkulation.ipynb`](notebooks/01_beitragskalkulation.ipynb).

## Projektstruktur

```text
pkv-beitragskalkulation/
├── src/pkv_kalkulation/        # Python-Paket
│   ├── rechnungsgrundlagen.py
│   ├── kommutation.py
│   ├── praemie.py
│   ├── alterungsrueckstellung.py
│   ├── beitragsanpassung.py
│   ├── daten.py
│   ├── grafiken.py
│   └── cli.py
├── tests/                      # pytest, inkl. Referenzbeispiele
├── notebooks/                  # Analyse-Notebook
├── data/                       # Datenschema, Bezugsquellen, Demo-Daten
├── docs/                       # Methodik und Grafiken
├── scripts/                    # Hilfsskripte
├── .github/workflows/ci.yml    # Lint und Tests (Python 3.10–3.13)
├── pyproject.toml
└── Makefile
```

## Grenzen des Modells

Bewusste Vereinfachungen gegenüber der Praxis:

* Jährliche, vorschüssige Zahlweise; Ausscheiden am Jahresende.
* Storno altersabhängig statt dauerabhängig; kein Übertragungswert (§ 14 KVAV).
* Kein Verfahren nach Bahr für das Kopfschadenprofil, keine Ausgleichsverfahren.
* Kostenmodell und gesetzlicher Zuschlag vereinfacht; keine Limitierung, keine Mittel nach § 150 VAG.
* Unisex-Tafeln ohne Mischung aus geschlechtsspezifischen Bestandsanteilen.

Mögliche Erweiterungen sind als Ideen in [`CHANGELOG.md`](CHANGELOG.md) unter *Roadmap* gesammelt.

## Literatur

* Milbrodt, H.; Röhrs, M.: *Aktuarielle Methoden der deutschen privaten Krankenversicherung*, 2. Aufl., 2016.
* Krankenversicherungsaufsichtsverordnung (KVAV), §§ 1–16; VAG §§ 146, 149, 150, 155; VVG § 203.
* Deutsche Aktuarvereinigung: *Kopfschäden in der Kranken- und Pflegeversicherung* (2025).
* BaFin: *Wahrscheinlichkeitstafeln in der privaten Krankenversicherung*; PKV-Sterbetafeln.

## Lizenz

[MIT](LICENSE). Die Inhalte dienen Lern- und Demonstrationszwecken und sind keine aktuarielle Beratung.
