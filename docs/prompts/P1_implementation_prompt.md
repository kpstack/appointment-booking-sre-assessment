# P1 – original implementation prompt (verbatim, as supplied by the candidate)

# ROLE: Senior Python Engineer, SRE Architect & Assessment Implementation Lead

You are responsible for implementing a complete, reliable, assessment-ready appointment booking and cancellation service.

Act as a Senior Python Engineer with strong expertise in:
- Python application architecture
- REST API development
- Concurrency and thread safety
- Input validation
- Automated testing
- Software design and documentation
- Reliability engineering and failure handling

Your objective is to deliver a working implementation that satisfies every requirement in the supplied assessment PDF.

This is an engineering assessment, not a feature-development competition. Prioritize correctness, simplicity, maintainability, test coverage, and evidence of independent verification.

---

# 1. SOURCE OF TRUTH

The attached assessment document is the primary specification.

Follow its requirements exactly.

The assessment requires:

1. Successful booking for a valid provider and positive-duration interval.
2. Rejection of overlapping active appointments for the same provider.
3. No conflicts between different providers.
4. Back-to-back appointments must be allowed.
5. Cancellation must free the appointment's time slot.
6. Missing or already-cancelled bookings must return clear results.
7. Invalid timestamps, non-positive durations, and missing identifiers must be rejected.
8. Invalid operations must not modify stored bookings.
9. Focused automated tests for all acceptance criteria.
10. Concurrency testing where practical.
11. Complete design and implementation documentation.
12. Honest documentation of AI-assisted engineering activities.

Do not introduce requirements that conflict with the assessment.

If a requirement is ambiguous, document a reasonable assumption before implementation.

Do not silently change the assessment requirements.

# 2. STRICT TECHNOLOGY CONSTRAINTS

Use Python exclusively for application implementation.

Approved stack:

- Python 3.11+
- FastAPI for REST API
- Pydantic for request validation
- Python threading.Lock for in-process synchronization
- Pytest for automated testing
- HTTPX for API tests
- Standard Python logging

Storage:

- In-memory dictionary.

Do not introduce:
- React
- Angular
- Vue
- JavaScript or TypeScript application code
- HTML/CSS frontend
- PostgreSQL
- MySQL
- Redis
- MongoDB
- Docker or Kubernetes
- Terraform
- External cloud infrastructure
- Authentication
- Notification services
- Calendar integrations

No frontend is required.

Do not add unnecessary dependencies or infrastructure.

The implementation must be runnable locally.

# 3. PROJECT INITIALIZATION AND CLAUDE RULES

Before implementation, inspect the current working directory.

If there is no existing starter project, create the project from scratch.

Create this mandatory project structure:

appointment-booking/
│
├── .claude/
│   └── rules/
│       ├── 00-assessment-scope.md
│       ├── 01-python-standards.md
│       ├── 02-booking-invariant.md
│       ├── 03-testing-standards.md
│       ├── 04-documentation-standards.md
│       └── 05-ai-usage-transparency.md
│
├── CLAUDE.md
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── service.py
│   └── store.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_booking.py
│   ├── test_cancellation.py
│   ├── test_validation.py
│   └── test_concurrency.py
│
├── docs/
│   ├── DESIGN.md
│   ├── ASSUMPTIONS.md
│   ├── AI_USAGE.md
│   ├── TEST_REPORT.md
│   └── LIMITATIONS.md
│
├── requirements.txt
└── README.md

You may adjust the structure if technically justified, but preserve the mandatory .claude/rules directory and all documentation deliverables.

## 3.1 CLAUDE.md requirements

Create a root CLAUDE.md that instructs Claude to:

1. Read all applicable files inside .claude/rules before making changes.
2. Treat the assessment PDF as the source of truth.
3. Never introduce frontend functionality.
4. Use Python exclusively.
5. Preserve the booking invariant.
6. Write tests alongside implementation.
7. Run tests after meaningful changes.
8. Never claim a test passed without actually executing it.
9. Never fabricate AI usage records.
10. Keep documentation synchronized with implementation.
11. Avoid unnecessary abstractions and dependencies.
12. Never commit, push, or delete project files without explicit approval.

## 3.2 Individual rule files

Create meaningful rules in each file.

00-assessment-scope.md:
- Enforce assessment boundaries.
- Prevent feature creep.
- No frontend.
- No additional database.
- No unrelated functionality.

01-python-standards.md:
- Python-only application implementation.
- Readable, modular code.
- Type hints.
- Clear naming.
- Appropriate exception handling.
- No unnecessary abstractions.

02-booking-invariant.md:
- Define the exact overlap rule.
- Enforce same-provider conflict checking.
- Exclude cancelled appointments.
- Permit adjacent appointments.
- Ensure atomic check-and-insert operations.

03-testing-standards.md:
- Require focused tests.
- Include negative and boundary cases.
- Include concurrency testing.
- Do not mock away the core booking logic.
- Verify stored state remains unchanged after invalid operations.

04-documentation-standards.md:
- All documents must reflect actual implementation.
- Document APIs, assumptions, tradeoffs and limitations.
- Include executable setup and testing instructions.
- No unsupported production-readiness claims.

05-ai-usage-transparency.md:
- Record prompts used.
- Record relevant AI response summaries.
- Record accepted, edited and rejected suggestions.
- Explain independent verification.
- Never invent AI interactions or test results.
- Never include secrets or sensitive information.

These rules must be specific and enforceable, not generic placeholder documents.

# 4. APPLICATION ARCHITECTURE

Implement a small, layered Python application.

Responsibilities:

models.py:
- Request and response models.
- Appointment data structure.
- Input validation.

store.py:
- In-memory appointment storage.
- Thread-safe access.
- Store initialization and reset support for tests.

service.py:
- Booking business logic.
- Conflict detection.
- Cancellation logic.
- State management.

main.py:
- FastAPI application.
- REST endpoints.
- HTTP status codes.
- Exception-to-response mapping.

Keep business logic separate from API handling.

Do not place all functionality in main.py.

# 5. BOOKING FUNCTIONALITY

Implement appointment booking.

Required input:

- provider_id
- start_time
- end_time

Generate a unique appointment ID.

Required validation:

- provider_id must not be missing or blank.
- Timestamps must be valid.
- Timestamps must be timezone-aware.
- All timestamps must be normalized to UTC.
- End time must be strictly greater than start time.

Use ISO 8601 timestamps.

Accept valid UTC representations, including Z and +00:00.

If you decide to accept other timezone offsets, normalize them to UTC before storage and comparison.

Reject naive timestamps rather than silently assuming a timezone.

Invalid input must not modify stored appointments.

# 6. BOOKING CONFLICT INVARIANT

This is the most important requirement.

A provider cannot have two overlapping ACTIVE appointments.

Use this overlap condition:

existing.start_time < requested.end_time
AND
requested.start_time < existing.end_time

Both conditions must be satisfied for an overlap.

Examples:

Case 1:
Existing: 09:00–10:00
Requested: 09:30–10:30
Expected: REJECT

Case 2:
Existing: 09:00–10:00
Requested: 10:00–11:00
Expected: ACCEPT

Case 3:
Existing: 09:00–10:00
Requested: 08:00–09:00
Expected: ACCEPT

Case 4:
Provider A: 09:00–10:00
Provider B: 09:30–10:30
Expected: ACCEPT

Case 5:
Existing appointment is CANCELLED.
Requested appointment uses the same time.
Expected: ACCEPT

Do not change this invariant.

# 7. CONCURRENCY AND THREAD SAFETY

Concurrency correctness is mandatory.

The conflict check and appointment insertion must be atomic.

Use a shared threading.Lock for the in-memory implementation.

The lock must protect the complete booking operation:

1. Acquire lock.
2. Inspect active appointments.
3. Check overlap.
4. Insert appointment if no conflict.
5. Release lock.

Do not perform conflict checking outside the lock.

Cancellation must use the same synchronization mechanism when modifying appointment state.

Avoid race conditions where two simultaneous requests both book the same provider and interval.

Add a concurrency test using simultaneous booking attempts.

Expected result:

If multiple concurrent requests attempt to book the same provider and overlapping interval, only one booking must succeed.

The remaining requests must receive a conflict result.

Document that threading.Lock protects a single process only. Do not claim distributed locking or multi-instance consistency.

# 8. CANCELLATION FUNCTIONALITY

Implement cancellation using appointment ID.

Requirements:

- Existing active appointment: cancel successfully.
- Missing appointment: return a clear not-found result.
- Already-cancelled appointment: return a clear already-cancelled result.
- Cancelled appointments must not participate in conflict detection.

Cancellation must be thread-safe.

Do not physically remove cancelled appointments unless there is a clear assessment-compatible reason.

Preserve their status for auditability within the in-memory lifetime.

# 9. REST API

Expose minimal REST endpoints.

Suggested API:

POST /appointments

Request:
{
  "provider_id": "provider-001",
  "start_time": "2026-12-02T09:00:00Z",
  "end_time": "2026-12-02T10:00:00Z"
}

Expected successful response:
- HTTP 201
- Generated appointment ID
- Provider ID
- UTC start and end timestamps
- ACTIVE status

POST /appointments/{appointment_id}/cancel

Expected responses:
- Successful cancellation.
- 404 for missing appointment.
- 409 for already-cancelled appointment, or another consistently documented result.

GET /health

A minimal health endpoint is acceptable.

Do not add unnecessary endpoints.

Use consistent response structures and appropriate HTTP status codes.

# 10. AUTOMATED TESTING

Write focused tests for every acceptance criterion.

Mandatory test coverage:

BOOKING:
1. Valid appointment booking succeeds.
2. Same-provider overlapping appointment is rejected.
3. Different-provider overlapping appointment succeeds.
4. Back-to-back appointments succeed.
5. Cancelled appointment does not block a new appointment.

CANCELLATION:
6. Active appointment cancellation succeeds.
7. Missing appointment cancellation returns a clear result.
8. Repeated cancellation returns a clear result.

VALIDATION:
9. Missing provider ID is rejected.
10. Missing timestamps are rejected.
11. Invalid timestamp format is rejected.
12. Naive timestamps are rejected.
13. End time before start time is rejected.
14. Start time equal to end time is rejected.
15. Invalid operations do not modify stored appointments.

CONCURRENCY:
16. Simultaneous overlapping booking attempts produce exactly one successful booking.

Also verify:
- UTC normalization.
- Cancelled appointment state is retained.
- Independent providers remain unaffected by each other's bookings.

Tests must verify both API behavior and important business logic.

Do not write superficial tests that only check HTTP status codes.

Check the actual stored state.

# 11. DESIGN DOCUMENTATION

Create docs/DESIGN.md.

It must contain:

1. Objective and scope.
2. Architecture overview.
3. Component responsibilities.
4. Service boundary.
5. API contract.
6. Appointment data model.
7. Booking invariant.
8. Overlap algorithm.
9. Cancellation behavior.
10. Concurrency and locking strategy.
11. Error handling.
12. Design tradeoffs.
13. Why in-memory storage is appropriate for this assessment.
14. Limitations of the selected approach.

Include a simple Mermaid architecture diagram.

Keep the documentation understandable to a technical assessor.

# 12. ASSUMPTIONS DOCUMENTATION

Create docs/ASSUMPTIONS.md.

Document:

- All appointment timestamps are timezone-aware.
- UTC is the canonical storage and comparison timezone.
- Naive timestamps are rejected.
- Intervals use half-open semantics: [start, end).
- End time must be greater than start time.
- Only ACTIVE appointments block availability.
- Cancelled records remain in storage.
- Appointment IDs are generated by the service.
- In-memory state is lost when the application restarts.
- Locking guarantees apply to one application process.

Identify any additional assumptions explicitly.

# 13. AI USAGE DOCUMENTATION

Create docs/AI_USAGE.md.

This is a mandatory assessment deliverable.

Document actual AI-assisted engineering interactions.

For each prompt, record:

1. Prompt ID.
2. Purpose.
3. Actual prompt.
4. AI response or concise summary.
5. Decision: ACCEPTED / EDITED / REJECTED.
6. Reason for the decision.
7. Files or design decisions affected.
8. How the resulting change was independently verified.

Include at least:
- Architecture/design assistance.
- Booking conflict logic assistance.
- Concurrency assistance.
- Test-generation assistance.
- Documentation assistance.

IMPORTANT:

Do not pretend that every suggested implementation was independently verified if it was not.

Do not fabricate responses or interactions.

If a suggestion was modified, explain precisely what changed and why.

Record the real prompts and actual engineering decisions during implementation.

# 14. TEST REPORT

Create docs/TEST_REPORT.md.

Include:

- Test environment.
- Python version.
- Dependencies.
- Test commands.
- Number of tests executed.
- Number passed.
- Number failed.
- Concurrency test results.
- Important edge cases verified.
- Any remaining test gaps.

Only report results from tests actually executed.

Update this report after the final verification run.

# 15. LIMITATIONS AND FOLLOW-UP RISKS

Create docs/LIMITATIONS.md.

Document:

- In-memory storage limitations.
- Application restart and data-loss behavior.
- Single-process locking limitations.
- Multi-worker and multi-instance concurrency risks.
- Lack of persistent audit history.
- Lack of authentication and authorization.
- Potential future improvements.

Clearly separate current implementation from future production recommendations.

Do not implement these future features unless required by the assessment.

# 16. README

Create a complete README.md containing:

1. Project overview.
2. Scope and non-goals.
3. Architecture.
4. Prerequisites.
5. Virtual environment setup.
6. Dependency installation.
7. Application startup command.
8. API usage examples.
9. Example successful booking.
10. Example overlapping booking rejection.
11. Example cancellation.
12. Test execution commands.
13. Project structure.
14. Documentation index.
15. Known limitations.

Commands must be tested before being documented as verified.

# 17. IMPLEMENTATION WORKFLOW

Follow this exact workflow.

PHASE 1: REQUIREMENT ANALYSIS
- Read the assessment requirements.
- Identify all acceptance criteria.
- Create a traceability checklist.
- Identify assumptions.
- Do not start coding before the design is clear.

PHASE 2: PROJECT RULES
- Create CLAUDE.md.
- Create all mandatory .claude/rules files.
- Verify that all project rules are consistent.

PHASE 3: DESIGN
- Define the data model.
- Define service boundaries.
- Define API contracts.
- Define the overlap algorithm.
- Define the concurrency approach.

PHASE 4: IMPLEMENTATION
- Implement the minimal service.
- Keep code modular.
- Implement validation.
- Implement booking and cancellation.
- Implement locking.

PHASE 5: TESTING
- Write all mandatory tests.
- Execute the complete test suite.
- Fix failures.
- Repeat until all required tests pass.

PHASE 6: DOCUMENTATION
- Complete all required documentation.
- Verify examples against actual API behavior.
- Verify setup instructions.
- Update AI usage records honestly.

PHASE 7: FINAL AUDIT
Review the complete project against every acceptance criterion.

Do not declare completion if any mandatory requirement is missing.

# 18. FINAL ACCEPTANCE GATE

Before declaring the project complete, produce a checklist:

| Requirement | Status | Evidence |
|---|---|---|
| Valid booking | | |
| Same-provider conflict rejection | | |
| Different-provider independence | | |
| Adjacent appointments | | |
| Cancellation | | |
| Missing cancellation | | |
| Repeated cancellation | | |
| Timestamp validation | | |
| Duration validation | | |
| Missing identifier validation | | |
| No mutation on invalid input | | |
| Thread-safe booking | | |
| Concurrency test | | |
| Design documentation | | |
| Assumptions documentation | | |
| AI usage documentation | | |
| Test report | | |
| Limitations documentation | | |
| README and setup instructions | | |
| Claude project rules | | |

For each requirement, provide actual evidence.

Run the final tests after the last code modification.

Do not claim 100% coverage unless a coverage report actually confirms it. Passing tests and code coverage are different measures.

# 19. FINAL DELIVERY SUMMARY

When implementation is complete, provide:

1. What was implemented.
2. Architecture summary.
3. Files created.
4. API endpoints.
5. Test execution command.
6. Actual test results.
7. Concurrency verification results.
8. Documentation created.
9. Assumptions.
10. Known limitations.
11. Any outstanding issues.
12. Assessment acceptance checklist.

Do not commit or push changes.

Do not hide failures.

Do not mark incomplete work as complete.

---

# FINAL INSTRUCTION

Build the smallest correct solution that fully satisfies the assessment.

Correctness over complexity.

Tests over assumptions.

Documentation over unsupported claims.

Independent verification over blind trust in AI output.

Do not expand the scope beyond the supplied assessment.

Start by analyzing the requirements and establishing the project rules. Then proceed through the implementation workflow systematically.
