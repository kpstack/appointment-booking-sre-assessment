import threading
from datetime import UTC

from app.models import Status
from app.store import store
from tests.conftest import slot

N = 50


def _race(client, payloads):
    barrier = threading.Barrier(len(payloads))
    codes: list[int] = []

    def worker(p):
        barrier.wait()
        codes.append(client.post("/appointments", json=p).status_code)

    threads = [threading.Thread(target=worker, args=(p,)) for p in payloads]
    [t.start() for t in threads]
    [t.join() for t in threads]
    return codes


def test_simultaneous_overlapping_bookings_exactly_one_succeeds(client):
    # different but overlapping intervals, same provider
    payloads = [
        {
            "provider_id": "p1",
            "start_time": f"2026-12-02T09:{i:02d}:00Z",
            "end_time": f"2026-12-02T10:{i:02d}:00Z",
        }
        for i in range(N)
    ]
    codes = _race(client, payloads)
    assert codes.count(201) == 1
    assert codes.count(409) == N - 1
    assert len(store.appointments) == 1


def test_simultaneous_identical_bookings_exactly_one_succeeds(client):
    codes = _race(client, [slot(9, 10)] * N)
    assert codes.count(201) == 1 and codes.count(409) == N - 1
    assert sum(a.status is Status.ACTIVE for a in store.appointments.values()) == 1


def test_simultaneous_different_providers_all_succeed(client):
    codes = _race(client, [slot(9, 10, f"p{i}") for i in range(N)])
    assert codes.count(201) == N


def test_service_level_race_without_http():
    """Same race directly on service.book (real lock, no HTTP layer)."""
    from datetime import datetime, timedelta

    from app import service
    from app.models import BookingRequest

    base = datetime(2026, 12, 2, 9, tzinfo=UTC)
    reqs = [
        BookingRequest(
            provider_id="p1",
            start_time=(base + timedelta(minutes=i)).isoformat(),
            end_time=(base + timedelta(minutes=i + 90)).isoformat(),
        )
        for i in range(N)
    ]
    barrier = threading.Barrier(N)
    results: list[str] = []

    def worker(r):
        barrier.wait()
        try:
            service.book(r)
            results.append("ok")
        except service.ConflictError:
            results.append("conflict")

    ts = [threading.Thread(target=worker, args=(r,)) for r in reqs]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert results.count("ok") == 1 and results.count("conflict") == N - 1
    assert len(store.appointments) == 1
