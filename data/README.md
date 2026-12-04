# Daten

## Demo-Daten (im Repository)

`beispiel/beispiel_rechnungsgrundlagen.csv` ist **synthetisch** und wird von
`scripts/exportiere_beispieldaten.py` erzeugt. Die Tafel hat eine plausible Form
(Gompertz–Makeham-Sterblichkeit, altersabhängiges Storno, exponentiell steigendes
Kopfschadenprofil), ist aber **keine** amtliche Tafel. Sie dient nur dazu, das Projekt ohne
externe Downloads lauffähig zu machen.

## Echte deutsche Rechnungsgrundlagen

| Daten | Herausgeber | Verwendung im Projekt |
|---|---|---|
| Wahrscheinlichkeitstafeln in der privaten Krankenversicherung (Kopfschäden nach Alter und Leistungsart) | BaFin | Spalte `k` (Profil), Grundkopfschaden `G` |
| PKV-Sterbetafel (jährlich) | PKV-Verband, veröffentlicht von der BaFin | Spalte `q` |
| Allgemeine Sterbetafeln | Statistisches Bundesamt (GENESIS) | Vergleich mit der PKV-Sterbetafel |
| Zahlenbericht / Brancheninformationen | PKV-Verband | Plausibilisierung (Bestände, AR) |

Die Dateien findest du auf den Statistikseiten von BaFin, PKV-Verband und Destatis. Bitte beachte
die jeweiligen **Nutzungsbedingungen**. Lege Originaldateien im Ordner `data/raw/` ab. Er ist per
`.gitignore` ausgeschlossen. Committe nur Aufbereitungsskripte und Quellenangaben, nicht die
Originaldaten.

## CSV-Schema

| Spalte | Pflicht | Beschreibung |
|---|---|---|
| `alter` | ja | ganzzahlig, aufsteigend, lückenlos |
| `q` | ja | Sterbewahrscheinlichkeit in [0, 1]; `q = 1` nur im letzten Alter |
| `k` | ja | Kopfschadenprofil (normiert) oder Kopfschäden in Euro mit `G = 1` |
| `w` | nein | Stornowahrscheinlichkeit (Standard 0) |

Trennzeichen `,` mit Dezimalpunkt **oder** `;` mit Dezimalkomma (Excel-Export) werden automatisch erkannt.

```csv
alter,q,w,k
20,0.00034732,0.08,0.49826414
21,0.00036279,0.078,0.51557956
...
```

## Unisex

Seit dem 21.12.2012 sind PKV-Tarife geschlechtsunabhängig zu kalkulieren. Liegen Tafeln getrennt
nach Geschlecht vor, kannst du sie über einen angenommenen Bestandsanteil mischen, z. B.
`q = a * q_m + (1 - a) * q_f`. Diese Annahme gehört dokumentiert.
