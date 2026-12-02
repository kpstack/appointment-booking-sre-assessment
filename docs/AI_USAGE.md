# AI usage record

All AI work was done by Claude Code (model Sonnet 5.5) in two prompts from the candidate. Two prompts only: the "architecture, conflict logic, concurrency, tests, documentation" categories were each covered inside these prompts rather than by separate interactions.

- **P1 – implementation.** Full text: [`prompts/P1_implementation_prompt.md`](prompts/P1_implementation_prompt.md) (verbatim).
- **P2 – audit, hardening, publication.** Summary: [`prompts/P2_audit_publish_prompt_summary.md`](prompts/P2_audit_publish_prompt_summary.md).

## P1 – response summary
Created the project layout, six rule files, `CLAUDE.md`, four app modules, tests, and docs; ran the tests and exercised the API with curl.

| # | Suggestion / decision | Decision | Reason | Files | Verification |
|---|---|---|---|---|---|
| a | Layered design models/store/service/main | ACCEPTED | Matches prompt | `app/*` | Tests go through the real API |
| b | Overlap rule exactly as specified | ACCEPTED | Required invariant | `service.py::_overlaps` | Overlap, containment, adjacency tests |
| c | One `threading.Lock` around check+insert and cancel | ACCEPTED | Required | `store.py`, `service.py` | 50-thread tests; lock-removal run failed 2 of 3 times (not re-run after P2) |
| d | `AwareDatetime` alone for timestamps | EDITED | Would accept epoch numbers; added before-validator requiring strings | `models.py` | Numeric-timestamp case rejected |
| e | Convert non-UTC offsets to UTC | EDITED (added) | Needed for correct comparison | `models.py` | `test_non_utc_offset_normalised_to_utc` |
| f | Custom 400 for validation errors | REJECTED | Not required; kept FastAPI 422 | `main.py` | Documented in ASSUMPTIONS.md |
| g | Repeated cancel returns 409 | ACCEPTED | Clear, distinguishable result | `main.py` | Cancellation test |
| h | Docs and README | ACCEPTED, then revised in P2 | README examples were run live | `docs/*`, `README.md` | curl run |

## P2 – response summary and decisions
| # | Finding / decision | Decision | Reason | Files | Verification |
|---|---|---|---|---|---|
| i | Audit found a real defect: timestamps like `0001-01-01T00:00:00+05:00` raised `OverflowError` during UTC conversion and returned HTTP 500 (reproduced before fixing) | FIXED | Invalid input must be rejected, not crash | `models.py` | New test `test_out_of_range_after_utc_conversion_is_422_not_500` |
| j | Added a service-level concurrency test with no HTTP layer | ACCEPTED | Exercises real lock directly | `tests/test_concurrency.py` | Passed; 25 repeat runs on 3.11 and 3.14, 0 failures |
| k | Replaced `httpx` with `httpx2` for tests | ACCEPTED | Removes the Starlette 1.10 deprecation warning; `-W error::DeprecationWarning` is now set in `pyproject.toml` | `requirements-dev.txt`, `pyproject.toml` | Clean-venv runs on 3.11-3.14 |
| l | Pinned exact dependency versions; split runtime and dev requirements | ACCEPTED | Reproducibility | `requirements*.txt` | Clean installs |
| m | Ruff autofix replaced `timezone.utc` with `UTC` and `(str, Enum)` with `StrEnum` (the latter flagged "unsafe" by Ruff) | ACCEPTED | Both exist in Python 3.11+; JSON output is unchanged | `models.py`, `service.py` | Tests pass on 3.11-3.14 |
| n | Added CI workflow, `.gitignore`, traceability doc, coverage | ACCEPTED | Requested | `.github/`, `.gitignore`, `docs/*` | YAML parse; CI run 46828737568: all four Python jobs succeeded |
| o | Did not add a license | – | Candidate has not approved a license choice | – | – |

## Work still requiring candidate review
- The candidate has **not** yet reviewed the source code, tests or docs; nothing here claims they have. Please review and add your own notes, particularly: the 422/409 status choices, the decision to accept non-UTC offsets, and the `httpx2` swap.
- `.claude/rules/` and `CLAUDE.md` are AI-written.
- The assessment PDF is intentionally not in the repository.
- No secrets were included in prompts or records.

## Not verified
- Behaviour under multiple uvicorn workers.
- Branch coverage (only line coverage was measured).
