# n8n-Workflow: PKV-Aktuar-Assistent

Hier liegt der exportierte n8n-Workflow des KI-Agenten (`pkv-aktuar-agent.json`).

Aufbau: **Chat Trigger → AI Agent (Google Gemini) + Simple Memory + HTTP Request Tool**.
Das Tool `praemie_berechnen` ruft `GET https://pkv-beitragskalkulation.onrender.com/praemie`
auf; das Eintrittsalter setzt der Agent selbst per
`{{ $fromAI('eintrittsalter', 'Eintrittsalter der Person in Jahren, z.B. 30', 'number') }}`.

## Importieren

1. In n8n: **Workflows → ⋯ → Import from File** und die JSON-Datei wählen.
2. Beim Knoten *Google Gemini Chat Model* eigene Zugangsdaten (API-Key) auswählen.
   Die Datei enthält **keine** Zugangsdaten.
3. Speichern und im Chat fragen, z. B. „Was kostet der Beitrag bei Eintrittsalter 30?"
