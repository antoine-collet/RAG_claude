.PHONY: build up down lab logs download-data smoke shell

build:
	docker compose -f docker/docker-compose.yml build

up:
	docker compose -f docker/docker-compose.yml up -d

down:
	docker compose -f docker/docker-compose.yml down

lab: up
	@echo "JupyterLab: http://localhost:8888"

logs:
	docker compose -f docker/docker-compose.yml logs -f lab

shell:
	docker compose -f docker/docker-compose.yml exec lab bash

download-data:
	docker compose -f docker/docker-compose.yml exec lab bash scripts/download_ebm_nlp.sh

smoke:
	docker compose -f docker/docker-compose.yml exec lab python -m covidence.llm_client --smoke
