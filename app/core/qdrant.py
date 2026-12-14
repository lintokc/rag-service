import logging
import time

from qdrant_client import QdrantClient

from app.core.config import Settings

log = logging.getLogger(__name__)


def make_client(settings: Settings) -> QdrantClient:
    return QdrantClient(url=settings.qdrant_url, timeout=settings.qdrant_timeout_s)


def wait_for_qdrant(client: QdrantClient, settings: Settings) -> None:
    """Block until Qdrant answers, so compose start order doesn't need a healthcheck."""
    for attempt in range(1, settings.qdrant_wait_attempts + 1):
        try:
            client.get_collections()
            return
        except Exception as exc:  # connection refused while Qdrant boots
            log.info("waiting for qdrant (%d/%d): %s", attempt, settings.qdrant_wait_attempts, type(exc).__name__)
            time.sleep(settings.qdrant_wait_delay_s)
    raise RuntimeError(f"Qdrant not reachable at {settings.qdrant_url}")
