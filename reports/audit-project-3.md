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

## Re-audit and verification status

- Re-audited after skill rule updates.
- Critical fake-authentication finding: closed. Login now emits an HMAC-signed token with `sub`, `role`, `iat`, and `exp` claims.
- Missing and invalid Bearer credentials return HTTP 401 on protected task, user-mutation, report, and category-mutation routes.
- Seeded-login smoke test succeeded; a valid signed token created a task and returned HTTP 201.
- Python compilation and Flask `/`, `/health`, `/tasks`, and protected-route smoke checks pass.
- Post-refactor searches find no `fake-jwt-token-*` or card-prefix payment implementation in application source.
- Deprecated `User.query.get()` and `Task.query.get()` findings were replaced with `db.session.get(...)` in application route modules.
- Application and seed datetime usage was replaced from `datetime.utcnow()` to timezone-aware UTC-derived values.

## Re-audit 2026-11-26

**Status:** Phase 2 audit complete; no source files changed.

### [CRITICAL] Production signing fallback remains
- **File:** `config/settings.py:6`, `services/auth_service.py:18,37`
- **Description:** Authentication uses a development fallback signing key when JWT/SECRET variables are absent.
- **Impact:** A deployed process may accidentally accept tokens signed with a known development key.
- **Recommendation:** Require `JWT_SECRET` in production and fail startup when it is missing.

### [HIGH] Route modules remain too large and contain business logic
- **File:** `routes/task_routes.py:1-304`, `routes/user_routes.py:1-219`, `routes/report_routes.py:1-230`
- **Description:** Routes still perform validation, ORM workflows, serialization, and error handling.
- **Impact:** Difficult testing and unsafe duplicated rules.
- **Recommendation:** Extract controllers/services and keep routes as transport adapters.

### [HIGH] Bare exceptions and print-based error handling remain
- **File:** `routes/task_routes.py:64,140,208,241`, `routes/report_routes.py:191,213,228`, `routes/user_routes.py:93,135,155`
- **Description:** Broad/bare handlers swallow or print exception details inconsistently.
- **Impact:** Poor incident debugging and inconsistent responses.
- **Recommendation:** Use typed domain exceptions and centralized error middleware.

### [MEDIUM] N+1 relationship loading remains
- **File:** `routes/task_routes.py:44-53`, `routes/report_routes.py:65-70,99-101`
- **Description:** Task, user, category, and report operations load related records repeatedly.
- **Impact:** Query count grows with collection size.
- **Recommendation:** Use joined or select-in eager loading and aggregation.

### [MEDIUM] Collection endpoints lack pagination
- **File:** `routes/task_routes.py:13-64,245-304`, `routes/user_routes.py:13-27`, `routes/report_routes.py:161-230`
- **Description:** Collection and report endpoints remain unbounded.
- **Impact:** Memory and latency scale without limits.
- **Recommendation:** Add validated pagination and stable ordering.

### [MEDIUM] Duplicate validation remains
- **File:** `routes/task_routes.py:87-219`, `utils/helpers.py:45-117`
- **Description:** Status, priority, title, date, and tag rules are not fully centralized.
- **Impact:** Drift between create, update, and search behavior.
- **Recommendation:** Move validation to shared schemas/helpers or application services.

### [LOW] Print/debug logging remains
- **File:** `routes/task_routes.py:152-156,223-225,239-241`, `routes/user_routes.py:87-93,153-155`
- **Description:** Operational events and exception text use print statements.
- **Impact:** No structured observability and possible sensitive log leakage.
- **Recommendation:** Use framework logging with redaction and remove debug prints.

**Deprecated APIs:** No deprecated `Query.get()` or `datetime.utcnow()` usage remains in application source.

**Phase 2 status:** Awaiting explicit confirmation for Phase 3.

## Phase 3 validation matrix — 2026-11-26

| Finding | Action | Evidence |
|---|---|---|
| Fake authentication | Login emits HMAC-signed token with claims and expiration | 2 auth smoke tests pass |
| Protected routes | Missing/invalid Bearer tokens return 401 | Flask smoke: missing 401, invalid 401 |
| Legacy ORM API | Application source uses `db.session.get` | No `Query.get()` in application source |
| Naive datetime | UTC-derived timezone-aware values replace utcnow calls | No `datetime.utcnow()` in application source |
| Production signing key | Production environment requires `JWT_SECRET`/`SECRET_KEY` | Development fallback retained only outside production |
| Bare exceptions | Typed `AppError` handler added | Central error middleware registration remains |

**Python status:** Compilation and authentication smoke tests pass. Root, health, and task endpoints return 200; protected mutations return 401 without valid credentials.

## Re-audit 2026-11-27 — after playbook correction

**Status:** Phase 2 re-audit complete; no Phase 3 source changes were made by this audit.

### [HIGH] Route modules remain fat — OPEN
- **File:** `routes/task_routes.py:1-304`, `routes/user_routes.py:1-219`, `routes/report_routes.py:1-230`
- **Description:** The Task Manager routes still contain request parsing, validation, SQLAlchemy queries, serialization, transaction/rollback handling, and repeated catch blocks. The existence of an empty `controllers/` directory and a small central error handler does not satisfy controller/service extraction.
- **Impact:** Coupling and duplicate business rules remain; the previous validation matrix was insufficient because it did not prove the route responsibilities were removed.
- **Recommendation:** Extract each use case to controller/service/repository layers. Routes must only map methods/paths and pass data to controllers. Repositories own ORM operations; services own validation/workflows; controllers adapt HTTP data.
- **Gate:** Do not close this finding until `routes/task_routes.py` no longer contains `request`, `db.session`, `Task.query`, serialization loops, or `try/except` code.

### [HIGH] Bare/broad exceptions remain — OPEN
- **File:** `routes/task_routes.py:64,140,154,208,225,241`, `routes/report_routes.py:191,213,228`, `routes/user_routes.py:91,135,155`
- **Description:** Bare and broad exception handlers remain in route modules and some service code.
- **Impact:** Domain, validation, and infrastructure failures remain inconsistent and operational exceptions are printed or swallowed.
- **Recommendation:** Define typed validation/not-found/conflict/application errors, catch only known infrastructure exceptions at repository boundaries, and map all typed errors in centralized middleware.
- **Gate:** No `except:` or `except Exception` in route/controller/service code may remain.

- Python compilation passes and the authentication smoke test passes 2 tests.
- No `Query.get()` or `datetime.utcnow()` usage was found.
- The project is not complete under the strengthened Phase 3 gate: CRITICAL production signing fallback and HIGH route/exception findings remain open pending source and test evidence.

**Deprecated APIs:** No deprecated `Query.get()` or `datetime.utcnow()` usage remains in application source.

**Phase 2 status:** Re-audited and awaiting a Phase 3 rerun that closes the CRITICAL/HIGH gates.
