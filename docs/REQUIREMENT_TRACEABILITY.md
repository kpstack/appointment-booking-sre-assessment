# Requirement traceability

Verification: `pytest` run on Python 3.11, 3.12, 3.13, 3.14 in clean venvs, 34/34 passed on each (see TEST_REPORT.md). Status PASS means the named test exists and passed in those runs.

| # | Assessment requirement | Implementation | Test(s) | Status |
|---|---|---|---|---|
| 1 | Book a valid appointment (provider + positive interval) | `models.py::BookingRequest`, `service.py::book` | `test_booking.py::test_valid_booking_succeeds_and_is_stored` | PASS |
| 2a | Reject overlap with active appointment, same provider | `service.py::_overlaps`, `book` | `test_same_provider_overlap_rejected`, `test_contained_and_containing_overlap_rejected` | PASS |
| 2b | Different providers don't conflict | `service.py::book` (provider filter) | `test_different_provider_same_time_succeeds`, `test_simultaneous_different_providers_all_succeed` | PASS |
| 3 | Adjacent appointments allowed | half-open overlap rule | `test_back_to_back_both_sides_succeed` | PASS |
| 4a | Cancelled appointment no longer blocks | `service.py::book` (ACTIVE only) | `test_cancelled_appointment_does_not_block_new_booking` | PASS |
| 4b | Cancel missing booking -> clear result | `service.py::cancel`, `main.py` 404 | `test_cancel_missing_returns_404_and_no_change` | PASS |
| 4c | Cancel already-cancelled -> clear result | `service.py::cancel`, `main.py` 409 | `test_repeated_cancel_returns_409_already_cancelled` | PASS |
| 5a | Reject invalid timestamps (format, naive, out of range) | `models.py` | `test_invalid_booking_rejected_without_mutation[payload6..10]`, `test_out_of_range_after_utc_conversion_is_422_not_500` | PASS |
| 5b | Reject non-positive durations | `models.py` order check | `...[payload11]` (end before start), `...[payload12]` (equal) | PASS |
| 5c | Reject missing identifiers | `models.py` | `...[payload0..3, 13]` | PASS |
| 5d | Rejections don't change stored bookings | validation precedes service | all validation tests assert `snapshot()` unchanged | PASS |
| 6a | Tests: success, overlap, adjacency, providers, cancel, invalid | `tests/` | see above | PASS |
| 6b | Concurrency: preserve locking, focused concurrency test | `store.py` lock, `service.py` | `test_concurrency.py` (4 tests; 25 repeat runs on 3.11 and 3.14, 0 failures) | PASS |
| 7 | AI use record with prompts, decisions, verification | `docs/AI_USAGE.md` | n/a (document) | PASS (candidate review pending) |
| 8 | UTC timestamps, assumptions stated | `models.py`, `docs/ASSUMPTIONS.md` | `test_non_utc_offset_normalised_to_utc`, `test_plus_zero_offset_accepted` | PASS |
| 9 | Design spec | `docs/DESIGN.md` | n/a | PASS |
| 10 | Setup/run instructions + test commands | `README.md` | commands executed in clean venvs | PASS |
| 11 | Assumptions/invariant note | `docs/ASSUMPTIONS.md`, `.claude/rules/02-booking-invariant.md` | n/a | PASS |
| 12 | Limitations summary | `docs/LIMITATIONS.md` | n/a | PASS |
