"""Ingestion entry point: `python -m app.ingest`.

Skeleton stage: validates the knowledge base and checks Qdrant is reachable.
Chunking, embedding and indexing are the next step. Until then /readyz
reports the index as missing.
"""

import json
import logging
import sys
from collections import Counter

from app.core.config import get_settings
from app.core.qdrant import make_client, wait_for_qdrant

log = logging.getLogger("ingest")

REQUIRED_FIELDS = ("id", "url", "contents", "article_type")


def load_kb(path) -> list[dict]:
    """Read the KB and fail loudly on malformed records instead of indexing them."""
    articles, seen = [], set()
    with path.open(encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            rec = json.loads(line)
            missing = [k for k in REQUIRED_FIELDS if not rec.get(k)]
            if missing:
                raise ValueError(f"{path}:{lineno}: missing {missing}")
            if rec["id"] in seen:
                raise ValueError(f"{path}:{lineno}: duplicate id {rec['id']}")
            seen.add(rec["id"])
            articles.append(rec)
    return articles


def main() -> int:
    settings = get_settings()
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")

    articles = load_kb(settings.kb_path)
    types = Counter(a["article_type"] for a in articles)
    chars = sum(len(a["contents"]) for a in articles)
    log.info("loaded %d articles (%s chars) from %s: %s", len(articles), f"{chars:,}", settings.kb_path, dict(types))

    client = make_client(settings)
    wait_for_qdrant(client, settings)
    log.info("qdrant reachable at %s", settings.qdrant_url)

    log.warning("indexing not implemented yet: collection %r not written", settings.qdrant_collection)
    return 0


if __name__ == "__main__":
    sys.exit(main())
