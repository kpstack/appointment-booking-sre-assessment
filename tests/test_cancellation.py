from app.models import Status
from app.store import store
from tests.conftest import slot, snapshot


def _book(client, *a):
    return client.post("/appointments", json=slot(*a)).json()["id"]


def test_cancel_active_succeeds_and_record_retained(client):
    aid = _book(client, 9, 10)
    r = client.post(f"/appointments/{aid}/cancel")
    assert r.status_code == 200 and r.json()["status"] == "CANCELLED"
    assert store.appointments[aid].status is Status.CANCELLED  # kept, not removed


def test_cancelled_appointment_does_not_block_new_booking(client):
    aid = _book(client, 9, 10)
    client.post(f"/appointments/{aid}/cancel")
    r = client.post("/appointments", json=slot(9, 10))
    assert r.status_code == 201
    assert len(store.appointments) == 2


def test_cancel_missing_returns_404_and_no_change(client):
    _book(client, 9, 10)
    before = snapshot()
    r = client.post("/appointments/does-not-exist/cancel")
    assert r.status_code == 404 and r.json()["error"] == "not_found"
    assert snapshot() == before


def test_repeated_cancel_returns_409_already_cancelled(client):
    aid = _book(client, 9, 10)
    client.post(f"/appointments/{aid}/cancel")
    before = snapshot()
    r = client.post(f"/appointments/{aid}/cancel")
    assert r.status_code == 409 and r.json()["error"] == "already_cancelled"
    assert snapshot() == before


def test_other_provider_unaffected_by_cancel(client):
    a = _book(client, 9, 10)
    b = client.post("/appointments", json=slot(9, 10, "p2")).json()["id"]
    client.post(f"/appointments/{a}/cancel")
    assert store.appointments[b].status is Status.ACTIVE
