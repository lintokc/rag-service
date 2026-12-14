import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import health
from app.core.config import get_settings
from app.core.qdrant import make_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    app.state.qdrant = make_client(settings)
    yield
    app.state.qdrant.close()


def create_app() -> FastAPI:
    app = FastAPI(title="rag-service", version="0.1.0", lifespan=lifespan)
    app.include_router(health.router)
    return app


app = create_app()
