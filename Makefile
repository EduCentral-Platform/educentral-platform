.PHONY: install lint format test build graph docker-up docker-down

install:
	cd backend && uv sync
	cd frontend && npm ci

lint:
	cd backend && uv run ruff check .
	cd frontend && npm run lint

format:
	cd backend && uv run ruff format .
	cd frontend && npm run format

test:
	cd backend && uv run pytest
	cd frontend && npm run test

build:
	cd frontend && npm run build

graph:
	PYTHONHASHSEED=0 uv run --project backend graphify update .

docker-up:
	docker compose up --build --wait --wait-timeout 180

docker-down:
	docker compose down
