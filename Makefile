.PHONY: install test lint format grafiken daten clean

install:
	pip install -e ".[dev]"

test:
	pytest --cov=pkv_kalkulation --cov-report=term-missing

lint:
	ruff check .
	ruff format --check .

format:
	ruff check --fix .
	ruff format .

grafiken:
	pkv-kalkulation grafiken --ausgabe docs/img

daten:
	python scripts/exportiere_beispieldaten.py

clean:
	rm -rf .pytest_cache .ruff_cache .coverage build dist *.egg-info src/*.egg-info
	find . -name __pycache__ -type d -exec rm -rf {} +
