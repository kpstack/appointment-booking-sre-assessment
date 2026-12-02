# Limitations and follow-up risks

## Current implementation
- **In-memory only:** all data is lost on restart.
- **Single-process lock:** `threading.Lock` does not protect multiple uvicorn workers or instances; running more than one would allow double-booking.
- **No audit history:** cancelled records are kept only for the process lifetime; no event log.
- **No auth:** anyone can book or cancel any appointment.
- **Linear scan** of all appointments per booking; no provider index, no pagination, no listing endpoint.
- **No upper bound** on interval length or distance in the past/future.
- Provider IDs are not validated against a registry.
- Concurrency tests passed in every run, and failed in 2 of 3 runs with the lock removed (see TEST_REPORT.md). A passing run is evidence, not proof, of race freedom.
- Requires `httpx2` (test client dependency) because Starlette 1.10 deprecates `httpx` for `TestClient`; only tested on Python 3.11-3.14.

## Future production recommendations (not implemented)
- Persistent store with a database-enforced constraint (e.g. exclusion constraint on provider + time range) or transactional locking.
- Authentication/authorisation and per-user ownership of appointments.
- Append-only audit log.
- Per-provider index; listing/query endpoints if needed.
