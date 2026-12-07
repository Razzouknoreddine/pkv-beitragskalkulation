# Changelog

Format nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), Versionierung nach
[Semantic Versioning](https://semver.org/lang/de/).

## [Unreleased]

### Hinzugefügt
- Web-API (`pkv_kalkulation.api`, FastAPI) mit den Werkzeugen Prämie, Alterungsrückstellung,
  Beitragsanpassung und Prämientabelle für KI-Agenten (z. B. n8n).
- `render.yaml` für kostenloses Hosting auf Render.com.

## [0.1.0] – 2026-12-04

### Hinzugefügt
- Validierte Rechnungsgrundlagen inkl. Höchstrechnungszins (§ 4 KVAV).
- Kommutationswerte, Renten- und Leistungsbarwerte.
- Netto- und Bruttoprämie nach dem Äquivalenzprinzip, Prämientabellen.
- Prospektive und retrospektive Alterungsrückstellung, Bestandsrückstellung.
- Beitragsanpassung: auslösender Faktor, Schwellenwertprüfung, neue Bestandsprämie.
- CSV-Import, synthetische Demo-Daten, Referenzbeispiel (DGVFM-Workshop).
- Kommandozeile `pkv-kalkulation`, Standardgrafiken, Notebook.
- CI mit ruff und pytest (Python 3.10–3.13).

## Roadmap

- [ ] Import-Skripte für BaFin-Wahrscheinlichkeitstafeln und PKV-Sterbetafel.
- [ ] Dauerabhängiges Storno und Übertragungswert (§ 14 KVAV).
- [ ] Kopfschadenprofil nach dem Verfahren nach Bahr; Ausgleichsverfahren.
- [ ] Unisex-Mischung aus geschlechtsspezifischen Tafeln.
- [ ] Monte-Carlo-Simulation des Zufallsrisikos in Abhängigkeit von der Bestandsgröße.
- [ ] Projektion eines Bestands über mehrere Beitragsanpassungen.
