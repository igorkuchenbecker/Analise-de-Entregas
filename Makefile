.PHONY: install dev-api dev-web test build run

install:
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt
	cd frontend && npm install

dev-api:
	.venv/bin/uvicorn backend.app.main:app --reload --port 8000

dev-web:
	cd frontend && npm run dev

test:
	.venv/bin/pytest -q
	cd frontend && npm test

build:
	cd frontend && npm run build

run: build
	.venv/bin/uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
