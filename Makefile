.PHONY: test lint dev ui

lint:
	ruff check .

test:
	pytest -q

dev:
	pip install -e ".[dev]"

ui:
	pip install -e ".[ui]"
	streamlit run app.py
