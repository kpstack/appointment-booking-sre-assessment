# Testing standards
- Every acceptance criterion has at least one test; each test checks one behaviour.
- Include negative and boundary cases (adjacent, equal start/end, naive timestamp, blank id).
- Include a multi-threaded test: N simultaneous overlapping bookings -> exactly one 201, rest 409.
- Never mock the service, store, or lock. Use the real app via `TestClient`.
- After every invalid operation assert the store contents are unchanged (compare snapshots).
- Assert stored state, not just HTTP status codes.
- Each test starts from an empty store (`conftest.py` autouse fixture).
