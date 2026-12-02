# Project instructions

1. Read every file in `.claude/rules/` before making changes.
2. The assessment PDF (`AI_Assessment.pdf`, "AI-Assisted Engineering Assessment: Appointment Booking") is the source of truth.
3. Never add frontend functionality.
4. Python only.
5. Preserve the booking invariant (`.claude/rules/02-booking-invariant.md`).
6. Write tests alongside implementation.
7. Run the tests after every meaningful change: `.venv/bin/python -m pytest -v`.
8. Never claim a test passed without actually running it.
9. Never fabricate AI usage records.
10. Keep `docs/` and `README.md` in sync with the code.
11. No unnecessary abstractions or dependencies.
12. Never commit, push, or delete project files without explicit approval.
