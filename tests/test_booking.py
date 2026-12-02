from datetime import UTC, datetime

from app.models import Status
from app.store import store
from tests.conftest import slot


def test_valid_booking_succeeds_and_is_stored(client):
    r = client.post("/appointments", json=slot(9, 10))
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "ACTIVE" and body["provider_id"] == "p1" and body["id"]
    stored = store.appointments[body["id"]]
    assert stored.start_time == datetime(2026, 12, 2, 9, tzinfo=UTC)
    assert stored.status is Status.ACTIVE


def test_same_provider_overlap_rejected(client):
    client.post("/appointments", json=slot(9, 10))
    r = client.post(
        "/appointments",
        json=slot(9, 10).copy()
        | {"start_time": "2026-12-02T09:30:00Z", "end_time": "2026-12-02T10:30:00Z"},
    )
    assert r.status_code == 409 and r.json()["error"] == "conflict"
    assert len(store.appointments) == 1


def test_contained_and_containing_overlap_rejected(client):
    client.post("/appointments", json=slot(9, 12))
    assert client.post("/appointments", json=slot(10, 11)).status_code == 409
    assert client.post("/appointments", json=slot(8, 13)).status_code == 409


def test_different_provider_same_time_succeeds(client):
    assert client.post("/appointments", json=slot(9, 10, "A")).status_code == 201
    assert client.post("/appointments", json=slot(9, 10, "B")).status_code == 201
    assert len(store.appointments) == 2


def test_back_to_back_both_sides_succeed(client):
    assert client.post("/appointments", json=slot(9, 10)).status_code == 201
    assert (
        client.post("/appointments", json=slot(10, 11)).status_code == 201
    )  # starts at existing end
    assert (
        client.post("/appointments", json=slot(8, 9)).status_code == 201
    )  # ends at existing start


def test_non_utc_offset_normalised_to_utc(client):
    r = client.post(
        "/appointments",
        json={
            "provider_id": "p1",
            "start_time": "2026-12-02T10:00:00+01:00",
            "end_time": "2026-12-02T11:00:00+01:00",
        },
    )
    assert r.status_code == 201
    assert r.json()["start_time"].startswith("2026-12-02T09:00:00")
    assert store.appointments[r.json()["id"]].start_time.utcoffset().total_seconds() == 0
    # same instant expressed in UTC must conflict
    assert client.post("/appointments", json=slot(9, 10)).status_code == 409


def test_plus_zero_offset_accepted(client):
    r = client.post(
        "/appointments",
        json={
            "provider_id": "p1",
            "start_time": "2026-12-02T09:00:00+00:00",
            "end_time": "2026-12-02T10:00:00+00:00",
        },
    )
    assert r.status_code == 201
