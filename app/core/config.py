"""Service configuration, read from environment variables.

Every setting has a default that works with docker-compose.yml, so the stack
starts with no .env file. Override any of them in the environment.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "wixqa_kb"
    qdrant_timeout_s: float = 5.0
    # How long a starting service waits for Qdrant before giving up.
    qdrant_wait_attempts: int = 30
    qdrant_wait_delay_s: float = 1.0

    data_dir: Path = Path("data/wixqa")
    log_level: str = "INFO"

    @property
    def kb_path(self) -> Path:
        return self.data_dir / "kb_corpus.jsonl"


@lru_cache
def get_settings() -> Settings:
    return Settings()
