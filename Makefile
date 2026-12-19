.PHONY: help install test lint fmt demo api dev-up dev-down

help:
	@echo "install test lint fmt demo api dev-up dev-down"

install:
	python -m pip install -e ".[dev]"

test:
	python -m pytest -q --cov --cov-report=term-missing --cov-fail-under=80

lint:
	python -m ruff check .

fmt:
	python -m ruff format .

demo:
	python -m kurort_ai

api:
	python -m uvicorn services.api.main:app --reload --port 8080

dev-up:
	docker compose -f infra/docker-compose.yml up -d

dev-down:
	docker compose -f infra/docker-compose.yml down
