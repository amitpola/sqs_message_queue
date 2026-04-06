.PHONY: up down install generate run all clean

## Start LocalStack + PostgreSQL
up:
	docker-compose up -d
	@echo "Waiting for services to be ready..."
	@sleep 5

## Stop all containers
down:
	docker-compose down

## Install Python dependencies
install:
	pip install -r requirements.txt

## Populate the SQS queue with test messages
generate:
	./message-generators/linux   # change to 'darwin' on macOS or 'windows.exe' on Windows

## Run the ETL pipeline
run:
	cd src && python main.py

## Full flow: start services → install deps → generate messages → run pipeline
all: up install generate run

## Remove containers and volumes
clean:
	docker-compose down -v