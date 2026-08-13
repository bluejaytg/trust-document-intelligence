.PHONY: install test lint run

install:
	python -m pip install -e '.[dev]'

test:
	pytest

lint:
	ruff check .

run:
	uvicorn services.api.app.main:app --reload
