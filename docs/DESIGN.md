# Design

## 1. Objective and scope
Conflict-safe appointment booking and cancellation for one provider-based schedule, per the assessment PDF. No frontend, no database, no auth.

## 2. Architecture
```mermaid
flowchart LR
  C[Client] -->|HTTP JSON| M[main.py FastAPI]
  M -->|validated BookingRequest| S[service.py]
  S -->|with store.lock| T[store.py dict + Lock]
  M -. maps exceptions to 404/409 .-> C
```

## 3. Component responsibilities
- `models.py` – `BookingRequest` validation/UTC normalisation, `Appointment` record, `Status`, response model.
- `store.py` – `Store`: `appointments: dict[id, Appointment]` and one `threading.Lock`; `reset()` for tests.
- `service.py` – `book()`, `cancel()`, domain exceptions. All state access is under the lock.
- `main.py` – routes and exception-to-HTTP mapping only.

## 4. Service boundary
HTTP in, JSON out. `service.py` knows nothing about HTTP; `main.py` knows nothing about overlap rules.

## 5. API contract
| Endpoint | Success | Errors |
|---|---|---|
| `POST /appointments` `{provider_id,start_time,end_time}` | 201 appointment | 409 `conflict`; 422 invalid input |
| `POST /appointments/{id}/cancel` | 200 appointment (status CANCELLED) | 404 `not_found`; 409 `already_cancelled` |
| `GET /health` | 200 `{"status":"ok"}` | – |

Domain errors: `{"error": "<code>", "message": "..."}`. Validation errors use FastAPI's default 422 body.

## 6. Data model
`Appointment(id: uuid4 str, provider_id: str, start_time: UTC datetime, end_time: UTC datetime, status: ACTIVE|CANCELLED)`.

## 7. Booking invariant
A provider never has two overlapping ACTIVE appointments. Intervals are half-open `[start, end)`.

## 8. Overlap algorithm
For a request, scan stored appointments with the same `provider_id` and `status == ACTIVE`; conflict iff `existing.start < req.end and req.start < existing.end`. O(n) over all stored appointments (not indexed by provider).

## 9. Cancellation
Under the lock: missing id -> `NotFoundError`; already cancelled -> `AlreadyCancelledError`; otherwise set status `CANCELLED`. Records are kept, not deleted.

## 10. Concurrency
One `threading.Lock` held across the whole check-and-insert in `book()` and the whole status change in `cancel()`. FastAPI runs the sync handlers in a thread pool, so requests really do run in parallel threads. The lock covers **one process only**; multiple workers or instances each have their own state and lock.

## 11. Error handling
Pydantic rejects bad input (including timestamps that overflow when converted to UTC) before the service is called, so invalid requests cannot touch the store. Service exceptions are raised before any mutation.

## 12. Tradeoffs
- Single global lock: simple and correct, serialises all bookings (fine at this scale).
- Linear scan: simplest correct choice; no per-provider index.
- 422 for validation (FastAPI default) rather than custom 400.
- Repeated cancel is 409 rather than an idempotent 200, so the caller learns it was already cancelled.

## 13. Why in-memory
The assessment asks for a bounded, runnable slice with an in-memory store as the fallback. It keeps the focus on the invariant and its tests.

## 14. Limitations
See `LIMITATIONS.md`.
