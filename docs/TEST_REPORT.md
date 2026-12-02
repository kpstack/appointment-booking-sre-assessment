# Test report

All numbers come from runs executed on 2026-12-02.

## Environment
macOS (Darwin 24.6.0) for local runs. GitHub Actions (ubuntu-latest), run 46828737568 on commit def4499: Python 3.11, 3.12, 3.13 and 3.14 jobs all succeeded (ruff check, ruff format --check, pytest with coverage).

Dependencies (pinned in `requirements.txt` / `requirements-dev.txt`): fastapi 0.165.0, uvicorn 0.55.0, httpx2 2.17.0, pytest 9.2.0, pytest-cov 7.1.0, ruff 0.17.6 (pydantic 2.14.4 and starlette 1.10.0 are pulled in transitively by FastAPI).

## Results (clean virtualenv per version, `uv pip install -r requirements-dev.txt`, `pytest -q`)
| Python | Tests | Passed | Failed |
|---|---|---|---|
| 3.11.17 | 34 | 34 | 0 |
| 3.12.15 | 34 | 34 | 0 |
| 3.13.16 | 34 | 34 | 0 |
| 3.14.0 | 34 | 34 | 0 |

No other Python versions were tested. `pyproject.toml` turns DeprecationWarnings into errors; the earlier `httpx` TestClient warning is gone with `httpx2`.

## Lint / format
`ruff check .` and `ruff format --check .`: all passed (Python 3.14 venv).

## Coverage (`pytest --cov=app --cov-report=term-missing`, Python 3.14)
Line coverage: 105 statements, 0 missed, 100%. This is line coverage only (no branch coverage was measured) and does not prove correctness.

## Concurrency
- `test_concurrency.py` has 4 tests: 50 threads released by a barrier via HTTP (overlapping intervals; identical intervals), 50 different providers, and a direct `service.book` race with no HTTP layer. Expected: exactly one success and 49 conflicts for the overlapping cases; all succeed for different providers.
- Repeated runs of the file: 25 runs on 3.11 -> 0 failures; 25 runs on 3.14 -> 0 failures.
- Earlier sensitivity check (before this audit, 3 runs, lock replaced by a no-op in a throwaway script): 2 of 3 runs failed, so the tests can detect a missing lock. That check was not re-run on the final code.

## Edge cases verified
Adjacency both sides, containment, naive/garbage/numeric/out-of-range timestamps, zero and negative duration, blank/missing provider, UTC normalisation, cancelled record retained, no state change after any rejected request.

## Gaps
No branch coverage, no multi-worker test, no load test, no Windows run.
