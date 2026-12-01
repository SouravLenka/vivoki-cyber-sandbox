.PHONY: dev test build up down logs seed

dev:
	cd backend && uvicorn app.main:app --reload --port 8000

seed:
	cd backend && python seed.py

test:
	cd backend && pytest -q

build:
	docker compose build

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f --tail=100
