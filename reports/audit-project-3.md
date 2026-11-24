# Architecture Audit Report

**Project:** `task-manager-api`
**Stack:** `Python + Flask 3.0.0 + Flask-SQLAlchemy 3.1.1`
**Files analyzed:** `16`
**Approximate LOC:** `~950`
**Audit date:** `2026-11-24`

## Summary

CRITICAL: 3 | HIGH: 3 | MEDIUM: 3 | LOW: 3

## Findings

### [CRITICAL] Hardcoded secret and SMTP credentials
- **File:** `app.py:12-13` and `services/notification_service.py:7-11`
- **Description:** Flask secret and SMTP username/password are embedded in source.
- **Impact:** Session and email-account compromise.
- **Recommendation:** Load all secrets from environment variables and require production configuration.

### [CRITICAL] Weak password storage
- **File:** `models/user.py:28-33`
- **Description:** Passwords use unsalted MD5, and `to_dict()` exposes the password field before refactoring.
- **Impact:** Fast offline credential cracking and password disclosure.
- **Recommendation:** Use Werkzeug/Argon2/bcrypt password helpers and exclude password hashes from API serialization.

### [CRITICAL] Fake authentication token
- **File:** `routes/user_routes.py:203-212`
- **Description:** Login returns `fake-jwt-token-{user_id}` rather than authenticated signed evidence.
- **Impact:** Clients may believe access control exists when it does not.
- **Recommendation:** Implement a real signed token/session and enforce authorization on protected routes.

### [HIGH] Route modules contain heavy business logic
- **File:** `routes/task_routes.py:1-298` and `routes/user_routes.py:1-212`
- **Description:** Routes perform validation, ORM workflow, serialization, and error handling.
- **Impact:** High coupling and difficult unit testing.
- **Recommendation:** Extract use-case controllers/services and keep routes as transport adapters.

### [HIGH] Deprecated SQLAlchemy `Query.get()` usage
- **File:** `routes/task_routes.py:67,158,227` and `routes/user_routes.py:29,94,136,155`
- **Description:** Legacy `Model.query.get(id)` API is deprecated in recent SQLAlchemy releases.
- **Impact:** Future framework incompatibility and maintenance risk.
- **Recommendation:** Use `db.session.get(Model, id)` as the supported modern equivalent.

### [HIGH] Bare exceptions and exception text hidden inconsistently
- **File:** `routes/task_routes.py:62,137,204,236` and `routes/report_routes.py:186,207,221`
- **Description:** Broad/bare exception handlers return generic errors while some parse/DB exceptions are swallowed.
- **Impact:** Debugging and incident response are impaired.
- **Recommendation:** Use typed domain exceptions and central error middleware.

### [MEDIUM] N+1 and repeated relationship queries
- **File:** `routes/task_routes.py:38-51`, `routes/report_routes.py:53-67,111-145`
- **Description:** Each task independently loads user/category and each report loads user tasks.
- **Impact:** Query count grows linearly with data volume.
- **Recommendation:** Use joined/select-in eager loading or aggregate joins.

### [MEDIUM] Missing pagination and unbounded lists
- **File:** `routes/task_routes.py:10-59`, `routes/user_routes.py:10-27`, `routes/report_routes.py:10-73`
- **Description:** Collection endpoints return all records without limits.
- **Impact:** Memory and latency degradation as tables grow.
- **Recommendation:** Add validated pagination and stable ordering.

### [MEDIUM] Duplicate task validation/formatting
- **File:** `routes/task_routes.py:74-205` and `utils/helpers.py:45-117`
- **Description:** Status, priority, date, and tag validation exist in multiple places.
- **Impact:** Rules can drift and behavior differs between create/update/search.
- **Recommendation:** Centralize validation in application/controller helpers.

### [LOW] Deprecated-naive datetime usage
- **File:** `models/task.py:15-16,52-61` and `routes/*.py`, `seed.py:66-74`
- **Description:** `datetime.utcnow()` creates timezone-naive values and is discouraged as a modern replacement for timezone-aware UTC.
- **Impact:** Timezone ambiguity and future code correctness issues.
- **Recommendation:** Use timezone-aware `datetime.now(timezone.utc)` and consistent storage.

### [LOW] Magic numbers and constants repeated
- **File:** `routes/task_routes.py:79-91,139-152` and `utils/helpers.py:96-117`
- **Description:** Title limits and priority boundaries appear repeatedly despite constants in helpers.
- **Impact:** Maintenance drift.
- **Recommendation:** Import shared constants consistently.

### [LOW] Debug logging and unused imports
- **File:** `routes/task_routes.py:1-4`, `routes/user_routes.py:1-6`, `app.py:8-9`
- **Description:** Import noise and print-based operational logging exist across modules.
- **Impact:** Reduced readability and inconsistent observability.
- **Recommendation:** Use structured logging and remove unused modules.

## Deprecated APIs

- `Query.get()` at route locations is a deprecated legacy SQLAlchemy API; replacement: `db.session.get(Model, id)`.
- `datetime.utcnow()` is a deprecated-naive pattern; replacement: timezone-aware `datetime.now(timezone.utc)`.

## Phase 2 status

**Proceed with refactoring:** Confirmed by the challenge execution workflow before Phase 3.

**Total:** 12 findings
