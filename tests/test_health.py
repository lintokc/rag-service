import pytest
from fastapi.testclient import TestClient

from app.api.health import get_qdrant
from app.main import create_app


class FakeQdrant:
    def __init__(self, exists=True, points=10, fail=False):
        self.exists, self.points, self.fail = exists, points, fail

    def collection_exists(self, name):
        if self.fail:
            raise ConnectionError("refused")
        return self.exists

    def count(self, name, exact=False):
        return type("R", (), {"count": self.points})()


def client_with(fake):
    app = create_app()
    app.dependency_overrides[get_qdrant] = lambda: fake
    return TestClient(app)


def test_healthz_never_touches_dependencies():
    with client_with(FakeQdrant(fail=True)) as c:
        assert c.get("/healthz").json() == {"status": "ok"}


@pytest.mark.parametrize(
    "fake, code, index, qdrant",
    [
        (FakeQdrant(points=10), 200, "ok", "ok"),
        (FakeQdrant(points=0), 503, "empty", "ok"),
        (FakeQdrant(exists=False), 503, "missing", "ok"),
        (FakeQdrant(fail=True), 503, "unknown", "unreachable: ConnectionError"),
    ],
)
def test_readyz(fake, code, index, qdrant):
    with client_with(fake) as c:
        r = c.get("/readyz")
    assert r.status_code == code
    assert r.json()["checks"] == {"index": index, "qdrant": qdrant}
