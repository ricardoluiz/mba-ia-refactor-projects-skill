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
