local-run:
	fastapi dev app/main.py

build:
	docker-compose up --build -d

up:
	docker-compose up -d

down:
	docker-compose down -d

run-tests:
	uv run pytest -v

lint:
	ruff app tests

format:
	ruff --fix app tests