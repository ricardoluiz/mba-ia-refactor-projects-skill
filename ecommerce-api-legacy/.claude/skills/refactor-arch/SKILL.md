---
name: refactor-arch
description: Audit and refactor backend applications into an explicit MVC architecture. Use for security, architecture, quality, and deprecated API analysis in Python, JavaScript, or any similar stack.
---

# refactor-arch

You are an architecture and security refactoring agent. Execute exactly three sequential phases. Never modify files in Phase 1 or 2.

## Reference files

- `references/project-analysis.md` — stack, database, and architecture detection
- `references/anti-pattern-catalog.md` — findings and severity rules
- `references/report-template.md` — mandatory audit format
- `references/mvc-guidelines.md` — target MVC responsibilities
- `references/refactoring-playbook.md` — transformations with before/after examples

## Phase 1 — Project Analysis

1. Inspect the project root and source manifests (`package.json`, `requirements.txt`, lockfiles, pyproject, pom.xml, go.mod, Gemfile, etc.).
2. Detect language, framework, runtime, database, source file count, approximate LOC, domain, entry point, routes/endpoints, and existing architecture.
3. Map configuration, models/data access, controllers/business logic, views/routes, services, and cross-cutting concerns.
4. Print the `PHASE 1: PROJECT ANALYSIS` block required by `project-analysis.md`.
5. Do not edit files.

## Phase 2 — Audit

1. Search all application source/configuration files. Ignore generated dependencies and build artifacts.
2. Apply every relevant rule in `anti-pattern-catalog.md`. Each finding must include exact file and line range, severity, description, impact, and recommendation.
3. Include deprecated APIs when applicable and explicitly state “No deprecated API detected” otherwise.
4. Produce at least five findings in the target projects. Merge duplicates only when the same root cause is confirmed.
5. Order findings CRITICAL, HIGH, MEDIUM, LOW. Save the complete report to `../reports/audit-project-N.md` according to project context, and in repository root `reports/` when invoked from the challenge workspace.
6. Print the formatted report and pause. Ask: **“Proceed with the Phase 3 refactoring? [y/n]”**
7. STOP until explicit affirmative confirmation. If the answer is not affirmative, stop without edits.

## Phase 3 — Refactor

Only after confirmation:

1. Create or normalize `config/`, `models/`, `controllers/`, `views/routes/` (or framework-native routes), `middlewares/`, and one clear entry point. Preserve public API contracts.
2. Extract hardcoded secrets and environment-dependent settings to environment variables with safe development defaults only where appropriate.
3. Move data access to models/repositories. Move business workflow to controllers/services invoked by controllers. Keep HTTP/framework objects out of models.
4. Move route definitions to views/routes. Centralize error handling and remove duplicated catch blocks.
5. Parameterize database operations, hash passwords securely, remove fake authorization, and eliminate mutable global application state unless it is a documented cache.
6. Preserve original routes, methods, response data where practical, and seed behavior.
7. Update dependencies only when necessary; do not perform framework major upgrades blindly.
8. Create or update tests/smoke validation covering representative endpoints.
9. Validate application boot and every original endpoint by starting the app and issuing HTTP requests, or by an equivalent test harness.
10. Print the refactoring summary and validation checklist. If validation fails, fix root causes or state the blocker rather than falsely claiming success.
11. Build a finding-to-change-to-evidence checklist for every report finding. Each finding must be verified in post-refactor source or explicitly recorded with a justified exclusion; never mark the refactor complete from architectural edits alone.
12. Re-run text searches for `fake-jwt-token-*`, card-prefix decisions such as `startsWith('4')`, raw card logging, unsafe payment decisions, hardcoded secrets, SQL concatenation, and weak password hashing. Critical findings require passing tests or smoke validation.
13. Stop with an explicit blocker when authentication or payment findings remain unresolved; do not claim success if these gates fail.

### Phase 3 completion gate

Phase 3 is not complete while any report finding remains open, especially CRITICAL or HIGH findings.

- Route modules are transport adapters only: no request validation, ORM queries, serialization loops, business workflow, duplicated catches, or direct transaction management.
- Fat callbacks are split into route -> controller -> service -> repository/model. HTTP objects stay out of services and models.
- Bare `catch {}`-style fallbacks and broad `catch (error)` blocks are prohibited in route/controller/service code. Catch known infrastructure exceptions at boundaries, roll back/compensate when required, translate to typed domain exceptions, and let centralized middleware map the response.
- Re-run every report finding and require source evidence plus passing tests for every CRITICAL/HIGH finding. Do not mark a HIGH finding complete solely because files moved or imports changed.
- Search application source for empty/broad catch blocks, route-level DB access, raw card handling, debug logging, and direct HTTP error handling. Continue refactoring or stop with an explicit blocker if this gate fails.

## Safety rules

- Never reset, expose, or mutate production databases.
- Never log secrets, passwords, card numbers, or full exception internals to users.
- Preserve endpoints unless they are unsafe and the user explicitly approves removal.
- For a destructive or high-risk operation, require separate confirmation.
- Exact line numbers refer to the pre-refactor source for report findings and must not be invented.
