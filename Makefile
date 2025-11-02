local_run:
	fastapi dev app/main.py

build:
	docker-compose up --build

lint:
	ruff app tests

format:
	ruff --fix app tests