import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.store import store


@pytest.fixture(autouse=True)
def clean_store():
    store.reset()
    yield
    store.reset()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def slot(h1: int, h2: int, provider: str = "p1") -> dict:
    return {
        "provider_id": provider,
        "start_time": f"2026-12-02T{h1:02d}:00:00Z",
        "end_time": f"2026-12-02T{h2:02d}:00:00Z",
    }


def snapshot() -> dict:
    return {
        k: (v.provider_id, v.start_time, v.end_time, v.status)
        for k, v in store.appointments.items()
    }
