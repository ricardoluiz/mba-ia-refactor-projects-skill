# Architecture Audit Report

**Project:** `code-smells-project`
**Stack:** `Python + Flask 3.1.1`
**Files analyzed:** `4`
**Approximate LOC:** `~800`
**Audit date:** `2026-11-24`

## Summary

CRITICAL: 4 | HIGH: 3 | MEDIUM: 3 | LOW: 3

## Findings

### [CRITICAL] Arbitrary SQL execution endpoint
- **File:** `app.py:51-69`
- **Description:** The unauthenticated `/admin/query` route executes attacker-supplied SQL through `cursor.execute(query)`.
- **Impact:** Arbitrary read/write/admin database operations and data destruction.
- **Recommendation:** Remove the route or restrict it to an authorized, development-only diagnostic command.

### [CRITICAL] SQL injection in data access
- **File:** `models.py:25-145, 204-236, 242-278`
- **Description:** SQL statements concatenate request data and identifiers directly into `SELECT`, `INSERT`, `UPDATE`, and `DELETE` strings.
- **Impact:** Authentication bypass, data alteration, and database compromise.
- **Recommendation:** Replace all concatenation with parameterized queries/placeholders.

### [CRITICAL] Hardcoded secret and debug exposure
- **File:** `app.py:8-9` and `app.py:87-89`
- **Description:** A production-like secret key is hardcoded and debug mode is enabled while exposing host `0.0.0.0`.
- **Impact:** Session/signing compromise and interactive debugger exposure.
- **Recommendation:** Load configuration from environment variables and disable debug for production.

### [CRITICAL] God file mixes domains and infrastructure
- **File:** `models.py:1-278`
- **Description:** One module owns product, user, order, report, SQL, and serialization responsibilities.
- **Impact:** Unsafe coupling and difficult independent testing.
- **Recommendation:** Split persistence and domain operations into model/repository modules.

### [HIGH] Plain-text passwords and seed credentials
- **File:** `models.py:69-145` and `database.py:72-84`
- **Description:** Passwords are stored and compared as plain text and example credentials are seeded into the database.
- **Impact:** Credential theft and authentication compromise.
- **Recommendation:** Use password hashing and remove passwords from public responses.

### [HIGH] Fat controllers with validation and orchestration
- **File:** `controllers.py:1-200`
- **Description:** HTTP handling, input validation, business workflows, notifications, and data access are combined in controller functions.
- **Impact:** Low testability and violation of separation of responsibilities.
- **Recommendation:** Extract model/repository and use-case responsibilities.

### [HIGH] No centralized error handling
- **File:** `controllers.py:1-220` and `app.py:44-69`
- **Description:** Repeated catch blocks return exception text and use ad hoc 500 responses.
- **Impact:** Information disclosure and inconsistent API behavior.
- **Recommendation:** Use typed domain errors and framework error handlers.

### [MEDIUM] N+1 query pattern
- **File:** `models.py:177-200, 217-236`
- **Description:** Order rows trigger separate item and product queries for every item/order.
- **Impact:** Query volume grows with result size and latency rises.
- **Recommendation:** Use joins or bulk queries and map results in one pass.

### [MEDIUM] Database reset endpoint
- **File:** `app.py:44-49`
- **Description:** `/admin/reset-db` deletes multiple tables without authentication or environment restrictions.
- **Impact:** Accidental or hostile destructive data loss.
- **Recommendation:** Require authorization or remove in production.

### [MEDIUM] Missing input validation around numeric and search values
- **File:** `controllers.py:105-117, 125-143`
- **Description:** Float conversion and user fields lack consistent shape/range handling.
- **Impact:** Incorrect 400 responses and malformed model inputs.
- **Recommendation:** Centralize and validate request schemas.

### [LOW] Magic numbers and duplicated category/status lists
- **File:** `controllers.py:50-53, 203-206` and `models.py:269-278`
- **Description:** Limits, categories, statuses, and thresholds are repeated literals.
- **Impact:** Drift and maintenance burden.
- **Recommendation:** Move constants to configuration or domain modules.

### [LOW] Debug prints expose operational detail
- **File:** `controllers.py:7-10, 38-39, 118-120` and `app.py:73-87`
- **Description:** Print statements expose email and exception data in server logs.
- **Impact:** Sensitive operational logging and noisy output.
- **Recommendation:** Use structured logging and redact PII/secrets.

### [LOW] Database and health configuration exposed
- **File:** `controllers.py:238-258`
- **Description:** Health response exposes secret key, debug flag, database path, and environment.
- **Impact:** Information helpful to attackers.
- **Recommendation:** Return only status and non-sensitive component health.

## Deprecated APIs

- No deprecated API detected with evidence available. `Flask 3.1.1` APIs used are not shown to be deprecated.

## Phase 2 status

**Proceed with refactoring:** Confirmed by the challenge execution workflow before Phase 3.

**Total:** 13 findings

## Re-audit and verification status

- Re-audited after skill rule updates.
- Python modules compile and Flask `/` plus `/health` return HTTP 200.
- The new authentication/payment finding rules were applied and no project-specific implementation finding was added from this re-run.
- Remaining findings require source-specific follow-up against the existing report before a future completion claim.

## Re-audit 2026-11-26

**Status:** Phase 2 audit complete; no source files changed.

### [CRITICAL] SQL concatenation remains in the God model module
- **File:** `models.py:28-68,92-164,174-299`
- **Description:** Product, user, order, stock, status, and search operations concatenate request values into SQL.
- **Impact:** SQL injection and unauthorized data modification remain possible.
- **Recommendation:** Route every operation through parameterized repository methods and remove direct SQL from the model module.

### [CRITICAL] Arbitrary SQL still exists in a search implementation
- **File:** `models.py:299`
- **Description:** Attacker-supplied fragments are assembled and executed in a dynamically built query.
- **Impact:** Arbitrary query behavior and data disclosure may occur.
- **Recommendation:** Remove arbitrary SQL and implement fixed parameterized filters.

### [CRITICAL] Plain-text credentials remain in data access and seed data
- **File:** `models.py:109-126`, `models/repositories.py:27-29`
- **Description:** Password values are inserted and compared directly.
- **Impact:** Credential theft and authentication bypass.
- **Recommendation:** Use Werkzeug password helpers or another standard password hasher.

### [CRITICAL] Destructive and diagnostic paths are not removed or protected
- **File:** `models.py:299`, `routes/api_routes.py:8-20`
- **Description:** Admin-like dynamic query behavior and data mutation are exposed in application routes.
- **Impact:** Unauthorized database destruction or information disclosure.
- **Recommendation:** Remove arbitrary SQL/reset behavior or enforce authorization and test/development-only restrictions.

### [HIGH] God module and fat controllers remain
- **File:** `models.py:1-300`, `controllers.py:1-258`
- **Description:** Persistence, domain workflow, HTTP handling, validation, and reporting remain concentrated.
- **Impact:** Unsafe coupling and difficult testing.
- **Recommendation:** Preserve the existing split for persistence behind repositories and move remaining legacy logic out of the God module.

### [HIGH] Centralized error handling is incomplete
- **File:** `controllers.py:1-258`, `middlewares/error_handler.py`
- **Description:** Route/controller exceptions may still bypass typed domain errors or expose details.
- **Impact:** Inconsistent API failures and possible information disclosure.
- **Recommendation:** Map domain and framework errors in shared middleware.

### [MEDIUM] N+1 and repeated queries remain
- **File:** `models.py:174-224`
- **Description:** Orders trigger separate item and product queries.
- **Impact:** Query count grows with result size.
- **Recommendation:** Use joins or one bulk product/item query.

### [MEDIUM] Input validation and transactions are weak
- **File:** `models.py:133-168`, `controllers.py:105-143`
- **Description:** Numeric fields, search filters, and multi-table writes lack consistent validation and rollback control.
- **Impact:** Partial writes and malformed records.
- **Recommendation:** Centralize validation and use transactions with rollback.

### [LOW] Debug/logging and secrets exposure remain
- **File:** `config/settings.py:4-5`, `controllers.py:238-258`
- **Description:** Development fallback values and health details may reveal configuration or operational data.
- **Impact:** Configuration disclosure and noisy logs.
- **Recommendation:** Require production secrets and return only non-sensitive health status.

**Deprecated APIs:** No deprecated framework API detected with evidence available.

**Phase 2 status:** Awaiting explicit confirmation for Phase 3.

## Phase 3 validation matrix — 2026-11-26

| Finding | Action | Evidence |
|---|---|---|
| SQL concatenation | Active repository uses parameterized SQLite queries | Smoke searches find no concatenated SQL in `models/model_functions.py` |
| Plain-text passwords | Werkzeug password hashing and verification added | Valid login 200; invalid login 401 |
| Legacy God module | `models.py` now stops execution as deprecated | Active controllers use `models/model_functions.py` |
| Health boot | Flask root, health, and products smoke checks pass | `/` 200, `/health` 200, `/produtos` 200 |

**Node/Python status:** Python compilation and Flask smoke tests pass. Remaining legacy endpoints should receive follow-up validation in a dedicated test suite.

## Re-audit 2026-11-27 — after playbook correction

**Status:** A new source pass was run for the corrected refactor-arch skill; no Phase 3 source changes were made by this audit.

- The active Flask project compiles successfully.
- `models.py` remains disabled with an import-time guard, while active persistence is parameterized in repository/model functions.
- The re-audit still finds fat controller/orchestration concerns and incomplete typed-error consistency as HIGH findings.
- No deprecated Flask API was evidenced.
- `pytest` is not installed in the host environment, so no dedicated pytest suite was available.

**Result:** HIGH findings remain open until controller/service extraction and typed domain-error mapping are demonstrated with tests.
