# Mitwirken

1. Repository forken und einen Branch anlegen: `git checkout -b feature/mein-thema`
2. Entwicklungsumgebung: `pip install -e ".[dev]"`
3. Vor dem Commit: `make format && make lint && make test`
4. Neue Formeln mit einem Test gegen ein nachvollziehbares Rechenbeispiel absichern und in
   `docs/methodik.md` dokumentieren.
5. Pull Request mit kurzer Beschreibung der fachlichen Änderung öffnen.

Code, Docstrings und Doku sind auf Deutsch. Bezeichner verwenden die aktuarielle Notation
(z. B. `D`, `N`, `q`, `w`, `k`).
