.PHONY: up down ingest logs test

up:        ## build and start qdrant, ingest, api
	docker compose up --build

down:      ## stop everything (keeps the index volume)
	docker compose down

ingest:    ## re-run ingestion against the running qdrant
	docker compose run --rm ingest

logs:
	docker compose logs -f api

test:      ## unit tests (needs requirements-dev.txt installed)
	python -m pytest -q
