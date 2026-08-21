.PHONY: install dev run test lint fmt clean

install:
	pip install -r requirements.txt

dev:
	pip install -r requirements-dev.txt

run:
	python -m crooms run

test:
	pytest -v --cov=crooms --cov-report=term-missing

lint:
	ruff check src tests
	black --check src tests

fmt:
	black src tests
	ruff check --fix src tests

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf build dist *.egg-info .pytest_cache .ruff_cache
