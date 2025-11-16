local_run:
	fastapi dev app/main.py

build:
	docker-compose up --build -d

up:
	docker-compose up -d

down:
	docker-compose down -d

lint:
	ruff app tests

format:
	ruff --fix app tests