# rag-service

A containerised retrieval-augmented generation (RAG) service. It answers questions about a company knowledge base with cited sources, and it says so when the knowledge base doesn't contain the answer.

> Work in progress. This README grows as the service is built. Next: run instructions, architecture, decisions and limitations.

## The problem

Teams lose hours searching scattered documentation for answers that already exist. The service has to:

1. Answer natural-language questions over the knowledge base through an HTTP API.
2. Ground every answer in retrieved passages and cite them.
3. Refuse or hedge when the answer isn't in the knowledge base, rather than guess.
4. Measure itself with a reproducible evaluation harness.

## Running it

Requires Docker with Compose v2. No configuration is needed: every setting has a default.

```bash
docker compose up --build     # or: make up
```

This starts three services in order:

| Service | What it does |
|---|---|
| `qdrant` | Vector database, index kept in the `qdrant_data` volume |
| `ingest` | One-shot job: validates `data/wixqa/kb_corpus.jsonl`, waits for Qdrant, builds the index, exits |
| `api` | FastAPI on port 8000; starts only after `ingest` succeeds |

```bash
curl localhost:8000/healthz   # liveness: {"status":"ok"}
curl localhost:8000/readyz    # readiness: Qdrant reachable and index non-empty, else 503 with the failing check
```

> Status: skeleton. Ingestion validates the data but doesn't index it yet, so `/readyz` returns 503 with `"index": "missing"`. `POST /query` is not built yet.

### Configuration

| Variable | Default | Purpose |
|---|---|---|
| `API_PORT` | `8000` | Host port for the API |
| `QDRANT_PORT` | `6333` | Host port for Qdrant |
| `QDRANT_COLLECTION` | `wixqa_kb` | Collection name |
| `LOG_LEVEL` | `INFO` | Log level for api and ingest |

### Tests

```bash
python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt   # Windows: .venv\Scripts\pip
.venv/bin/python -m pytest -q                                           # or: make test
```

## Data

The knowledge base is the [WixQA](https://huggingface.co/datasets/Wix/WixQA) Help Center corpus, committed unmodified in [data/wixqa/](data/wixqa/) so nothing is downloaded at run time:

- `kb_corpus.jsonl`: 6,221 Help Center articles (snapshot 2024-12-02), the content that gets indexed.
- `qa_expertwritten.jsonl`: 200 real support tickets with expert-reviewed answers and gold `article_ids`, the main eval set.
- `qa_simulated.jsonl`: 200 questions distilled from support chats, with gold `article_ids`, a second eval set.

Attribution: [data/wixqa/LICENSE](data/wixqa/LICENSE).
