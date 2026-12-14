from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from qdrant_client import QdrantClient

from app.core.config import Settings, get_settings

router = APIRouter(tags=["health"])


def get_qdrant(request: Request) -> QdrantClient:
    return request.app.state.qdrant


@router.get("/healthz")
def healthz() -> dict:
    """Liveness: the process is up. Never touches dependencies."""
    return {"status": "ok"}


@router.get("/readyz")
def readyz(
    client: QdrantClient = Depends(get_qdrant),
    settings: Settings = Depends(get_settings),
) -> JSONResponse:
    """Readiness: Qdrant is reachable and the index exists and is non-empty."""
    checks: dict[str, str] = {}
    points = 0
    try:
        if client.collection_exists(settings.qdrant_collection):
            points = client.count(settings.qdrant_collection, exact=False).count
            checks["index"] = "ok" if points > 0 else "empty"
        else:
            checks["index"] = "missing"
        checks["qdrant"] = "ok"
    except Exception as exc:
        checks["qdrant"] = f"unreachable: {type(exc).__name__}"
        checks["index"] = "unknown"

    ready = all(v == "ok" for v in checks.values())
    body = {
        "status": "ready" if ready else "not_ready",
        "collection": settings.qdrant_collection,
        "points": points,
        "checks": checks,
    }
    return JSONResponse(body, status_code=200 if ready else 503)
