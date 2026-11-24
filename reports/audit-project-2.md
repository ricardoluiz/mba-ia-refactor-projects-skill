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
