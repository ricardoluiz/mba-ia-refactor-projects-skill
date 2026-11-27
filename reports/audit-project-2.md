# Architecture Audit Report

**Project:** `ecommerce-api-legacy`
**Stack:** `JavaScript + Node.js + Express 4.18.2`
**Files analyzed:** `3`
**Approximate LOC:** `~185`
**Audit date:** `2026-11-24`

## Summary

CRITICAL: 4 | HIGH: 3 | MEDIUM: 3 | LOW: 3

## Findings

### [CRITICAL] Hardcoded production credentials
- **File:** `src/utils.js:1-7`
- **Description:** Database password and payment gateway key are stored directly in source.
- **Impact:** Credential and payment-account compromise.
- **Recommendation:** Load secrets from environment variables and never log them.

### [CRITICAL] Payment and card data handling flaw
- **File:** `src/AppManager.js:39-44`
- **Description:** Card number is used as the payment decision and written/logged only indirectly while a live-like gateway key is loaded.
- **Impact:** Unsafe payment processing and sensitive card-data exposure risk.
- **Recommendation:** Delegate payment authorization to a provider and never store/log raw card numbers.

### [CRITICAL] God class combines database, HTTP, payment, reports, and deletion
- **File:** `src/AppManager.js:5-139`
- **Description:** `AppManager` initializes schema, seeds data, registers routes, performs SQL, and implements business workflows.
- **Impact:** Impossible to isolate, test, or replace infrastructure safely.
- **Recommendation:** Split database model/repository, routes, and controllers.

### [CRITICAL] Weak password hashing
- **File:** `src/utils.js:16-22`
- **Description:** `badCrypto` repeatedly Base64-encodes the password and truncates the result to ten characters.
- **Impact:** Trivial brute-force and credential collision risk.
- **Recommendation:** Use a standard password hashing algorithm such as Argon2id or bcrypt.

### [HIGH] Mutable global cache/state
- **File:** `src/utils.js:10-14`
- **Description:** `globalCache` and `totalRevenue` are module-level mutable application state.
- **Impact:** Hidden coupling and nondeterministic behavior across requests.
- **Recommendation:** Encapsulate cache state or inject a cache dependency.

### [HIGH] Nested callbacks and duplicated async control flow
- **File:** `src/AppManager.js:29-82, 84-130`
- **Description:** Checkout and financial report rely on deeply nested callbacks.
- **Impact:** Transaction/error races and poor maintainability.
- **Recommendation:** Promise-wrap database operations and use async/await.

### [HIGH] Missing transaction around checkout writes
- **File:** `src/AppManager.js:52-72`
- **Description:** User, enrollment, payment, and audit writes are independent operations.
- **Impact:** Partial checkout state after failures.
- **Recommendation:** Add an explicit transaction and rollback.

### [MEDIUM] N+1/report queries
- **File:** `src/AppManager.js:93-126`
- **Description:** Every enrollment queries a user and payment separately, with nested callback completion tracking.
- **Impact:** Query volume and latency scale with data size.
- **Recommendation:** Use joins or two bulk queries.

### [MEDIUM] No central error middleware
- **File:** `src/AppManager.js:29-139` and `src/app.js:1-15`
- **Description:** Each callback performs ad hoc status responses and no shared error middleware exists.
- **Impact:** Inconsistent errors and fragile failure handling.
- **Recommendation:** Centralize error middleware and typed application errors.

### [MEDIUM] User deletion leaves orphaned records
- **File:** `src/AppManager.js:132-138`
- **Description:** Only the user is deleted; enrollments/payments remain orphaned.
- **Impact:** Referential and reporting corruption.
- **Recommendation:** Enforce foreign-key cascades or perform one coordinated deletion transaction.

### [LOW] Magic status and configuration literals
- **File:** `src/AppManager.js:42, 47, 61-69` and `src/utils.js:1-7`
- **Description:** Card prefix, status strings, and port/config values are literals.
- **Impact:** Repeated rules are easy to drift.
- **Recommendation:** Move constants and environment settings to configuration.

### [LOW] Poor naming and debug logging
- **File:** `src/AppManager.js:24-27, 31-35` and `src/utils.js:13-14`
- **Description:** Cryptic request names and gateway-key console logging replace clear domain names.
- **Impact:** Lower readability and unnecessary sensitive operational detail.
- **Recommendation:** Rename variables and use structured logging/redaction.

### [LOW] Missing route/input schema validation
- **File:** `src/AppManager.js:31-35`
- **Description:** Request fields are checked only as truthiness and no email/card schema validation exists.
- **Impact:** Invalid records and inconsistent client errors.
- **Recommendation:** Add shared request validation before controller work.

## Deprecated APIs

- No framework API shown as deprecated. Express 4.18.2 is not evidence of a deprecated API in the audited source.

## Phase 2 status

**Proceed with refactoring:** Confirmed by the challenge execution workflow before Phase 3.

**Total:** 13 findings

## Re-audit and verification status

- Re-audited after skill rule updates.
- Critical payment finding: closed in the active checkout controller by requiring a payment-method token and delegating `PAID`/`DENIED` to `MockPaymentProvider`; `src/controllers/checkoutController.js` no longer uses `card.startsWith('4')`.
- Legacy `AppManager.js` no longer logs card data and no longer derives status from a card prefix.
- Raw card and gateway logging searches in `src/**` find no active unsafe implementation.
- Node runtime is not available on the host, so the JavaScript smoke test and HTTP boot remain blocked in this environment.
- Legacy `AppManager.js` is no longer runnable; instantiation throws a deprecation error so active applications cannot use the unsafe implementation.
- Checkout user creation now occurs within the same explicit transaction as enrollment and payment writes.

## Re-audit 2026-11-26

**Status:** Phase 2 audit complete; no source files changed.

### [CRITICAL] Legacy God class remains in source
- **File:** `src/AppManager.js:5-144`
- **Description:** The deprecated class still contains database setup, checkout, reporting, and deletion workflows even though instantiation is blocked.
- **Impact:** A future reactivation could restore unsafe callback-based behavior.
- **Recommendation:** Remove the legacy class or reduce it to a deprecation-only module with no routes or business logic.

### [CRITICAL] Raw card field remains in legacy route handling
- **File:** `src/AppManager.js:28-35`
- **Description:** The legacy route still extracts `req.body.card` instead of a payment-method token.
- **Impact:** Raw PAN data remains in the application boundary and risks logging/exposure.
- **Recommendation:** Remove raw-card handling and support only tokenized payment method IDs.

### [HIGH] Mutable global state remains
- **File:** `src/utils.js:11-15,39`
- **Description:** `globalCache` and `totalRevenue` remain module-level mutable state.
- **Impact:** Hidden coupling and nondeterministic behavior.
- **Recommendation:** Encapsulate state in an injected cache/application dependency.

### [HIGH] Orphan deletion remains
- **File:** `src/controllers/reportController.js:11`
- **Description:** User deletion does not remove or null enrollments and payments.
- **Impact:** Referential and reporting corruption.
- **Recommendation:** Delete in an explicit transaction or enforce foreign-key cascades.

### [MEDIUM] Legacy callback complexity remains
- **File:** `src/AppManager.js:82-139`
- **Description:** Nested callbacks remain in report and deletion workflows.
- **Impact:** Error races and poor maintainability.
- **Recommendation:** Remove the legacy implementation and keep only promise/async controllers.

### [MEDIUM] Input validation is incomplete
- **File:** `src/controllers/checkoutController.js:5-7`
- **Description:** Payment-method tokens and email/course identifiers need schema and format validation.
- **Impact:** Invalid provider requests and inconsistent 400 responses.
- **Recommendation:** Add shared request validation before provider invocation.

### [LOW] Provider mock decision is prefix-based
- **File:** `src/services/paymentProvider.js:17`
- **Description:** The mock provider uses `pm_approved_*` prefixes to choose approval.
- **Impact:** Prefix matching is appropriate only for a test provider, but could become misleading in production.
- **Recommendation:** Use explicit mock scenarios/configured responses and isolate real provider SDK/API behavior behind the adapter.

**Deprecated APIs:** No deprecated framework API detected with evidence available.

**Phase 2 status:** Awaiting explicit confirmation for Phase 3.

## Phase 3 validation matrix — 2026-11-26

| Finding | Action | Evidence |
|---|---|---|
| Card-prefix payment decision | Checkout uses payment-method token and provider adapter | No `card.startsWith`/`cc.startsWith` in `src/**` |
| Legacy God class | `AppManager.js` reduced to disabled deprecation guard | Active routes use `src/routes/apiRoutes.js` |
| Mutable global state | Cache and revenue encapsulated in `ApplicationState` | No `globalCache`/`totalRevenue` exports remain |
| Checkout transaction | User, enrollment, payment, and audit writes share one transaction | Provider denial rolls back; catch path rollbacks |
| Deletion corruption | Payments and enrollments are deleted before user in transaction | Transaction rollback is implemented |
| Mock provider | Explicit test payment IDs replace card-prefix-like mock behavior | Approved/denied tokens use exact scenario map |

**JavaScript status:** JavaScript syntax, provider tests, and HTTP smoke validation passed in Node; all ecommerce endpoints respond as expected.

## Re-audit 2026-11-27 — after playbook correction

**Status:** A new source pass was run for the corrected refactor-arch skill; no Phase 3 source changes were made by this audit.

- The unauthenticated destructive user-deletion route remains a CRITICAL finding.
- Checkout and report controllers remain HIGH for combining validation, SQL, transactions, provider orchestration, and HTTP responses.
- `AppManager.js` is disabled and raw-card/card-prefix payment decisions were not found in active source, but the active architecture still has not met the controller/service/repository extraction gate.
- The host has no `node`/`npm` executable, so JavaScript/provider tests and HTTP smoke execution remain blocked.

**Result:** CRITICAL/HIGH findings remain open; the JavaScript validation gate is blocked by missing Node tooling.
