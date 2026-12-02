import pytest

from tests.conftest import slot, snapshot

GOOD = slot(9, 10)


@pytest.mark.parametrize(
    "payload",
    [
        {k: v for k, v in GOOD.items() if k != "provider_id"},
        GOOD | {"provider_id": ""},
        GOOD | {"provider_id": "   "},
        GOOD | {"provider_id": None},
        {k: v for k, v in GOOD.items() if k != "start_time"},
        {k: v for k, v in GOOD.items() if k != "end_time"},
        GOOD | {"start_time": "not-a-date"},
        GOOD | {"end_time": "2026-13-45T99:00:00Z"},
        GOOD | {"start_time": 1700000000},
        GOOD | {"start_time": "2026-12-02T09:00:00"},  # naive
        GOOD | {"end_time": "2026-12-02T10:00:00"},  # naive
        GOOD | {"start_time": "2026-12-02T11:00:00Z"},  # end before start
        GOOD | {"end_time": GOOD["start_time"]},  # zero duration
        {},
    ],
)
def test_invalid_booking_rejected_without_mutation(client, payload):
    client.post("/appointments", json=slot(12, 13))  # pre-existing state
    before = snapshot()
    r = client.post("/appointments", json=payload)
    assert r.status_code == 422
    assert snapshot() == before


def test_non_json_body_rejected(client):
    assert client.post("/appointments", content=b"garbage").status_code == 422
    assert snapshot() == {}


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


@pytest.mark.parametrize(
    "start,end",
    [
        ("0001-01-01T00:00:00+05:00", "0001-01-02T00:00:00+05:00"),
        ("9999-12-31T23:00:00-05:00", "9999-12-31T23:30:00-05:00"),
    ],
)
def test_out_of_range_after_utc_conversion_is_422_not_500(client, start, end):
    r = client.post("/appointments", json=GOOD | {"start_time": start, "end_time": end})
    assert r.status_code == 422
    assert snapshot() == {}
