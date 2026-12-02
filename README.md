# Appointment Booking (SRE assessment)

[![python-tests](https://github.com/kpstack/appointment-booking-sre-assessment/actions/workflows/python-tests.yml/badge.svg)](https://github.com/kpstack/appointment-booking-sre-assessment/actions/workflows/python-tests.yml)

A small FastAPI service that books and cancels provider appointments without ever double-booking a provider. In-memory store, single process.

## Scope and non-goals
In scope: booking, cancellation, `/health`. Not in scope: frontend, database, auth, notifications, multi-instance consistency.

## Key capabilities
- Overlap-safe booking per provider, back-to-back slots allowed.
- Cancellation frees the slot; cancelled records are kept.
- Strict ISO 8601 validation; naive timestamps rejected; offsets normalised to UTC.
- Atomic check-and-insert under a `threading.Lock`.

## Stack
Python 3.11+ (tested on 3.11, 3.12, 3.13, 3.14), FastAPI, Pydantic, pytest, pytest-cov, Ruff. Exact versions: `requirements.txt`, `requirements-dev.txt`.

## Architecture
```mermaid
flowchart LR
  C[Client] -->|HTTP JSON| M[main.py FastAPI]
  M -->|validated BookingRequest| S[service.py]
  S -->|with store.lock| T[store.py dict + Lock]
```

## Booking invariant
A provider never has two overlapping ACTIVE appointments. Intervals are half-open `[start, end)`; conflict iff `existing.start < new.end and new.start < existing.end`, same provider, existing status ACTIVE.

## Install
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt   # runtime only: requirements.txt
```

## Run
Use a **single worker** (the lock is per process):
```bash
.venv/bin/uvicorn app.main:app --port 8000
```

## API
```bash
# book -> 201
curl -s -X POST localhost:8000/appointments -H 'content-type: application/json' \
  -d '{"provider_id":"provider-001","start_time":"2026-12-02T09:00:00Z","end_time":"2026-12-02T10:00:00Z"}'
# overlapping booking -> 409 {"error":"conflict",...}
curl -s -X POST localhost:8000/appointments -H 'content-type: application/json' \
  -d '{"provider_id":"provider-001","start_time":"2026-12-02T09:30:00Z","end_time":"2026-12-02T10:30:00Z"}'
# cancel -> 200; again -> 409 already_cancelled; unknown id -> 404 not_found
curl -s -X POST localhost:8000/appointments/<id>/cancel
```
Invalid input returns 422.

## Tests and checks
```bash
.venv/bin/python -m pytest -v
.venv/bin/python -m pytest --cov=app --cov-report=term-missing
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```
Latest local results: 34/34 passed on Python 3.11, 3.12, 3.13 and 3.14 (clean venvs); line coverage 100% (line coverage only); Ruff clean. Details: [TEST_REPORT](docs/TEST_REPORT.md).

## Documentation
[DESIGN](docs/DESIGN.md) · [ASSUMPTIONS](docs/ASSUMPTIONS.md) · [REQUIREMENT_TRACEABILITY](docs/REQUIREMENT_TRACEABILITY.md) · [AI_USAGE](docs/AI_USAGE.md) · [TEST_REPORT](docs/TEST_REPORT.md) · [LIMITATIONS](docs/LIMITATIONS.md)

## Limitations
Prototype, not a production scheduler: data lost on restart, lock covers one process only (multiple workers/instances can double-book), no auth, no audit log. See [LIMITATIONS](docs/LIMITATIONS.md).
