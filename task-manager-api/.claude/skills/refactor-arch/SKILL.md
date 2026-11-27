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
   - Route modules are transport adapters: define decorators/URL mappings and call a controller or service. Do not parse bodies/query parameters, run ORM queries, serialize domain objects, apply business decisions, or catch exceptions in route callbacks.
   - Split fat route callbacks by responsibility: controller performs request adaptation and maps use-case results, service owns orchestration/business rules, repository/model owns persistence.
4. Move route definitions to views/routes. Centralize error handling and remove duplicated catch blocks.
   - Bare `except:` and broad `except Exception` handlers are prohibited around route/use-case code. Catch only known infrastructure or framework exceptions at the repository boundary, translate them to typed domain/application exceptions, and raise rather than return HTTP responses or print internals.
   - The centralized middleware must handle typed classes for validation, not-found, conflict, authorization, and unexpected/internal failures. Never expose exception text or card/auth data in API responses or logs.
5. Parameterize database operations, hash passwords securely, remove fake authorization, and eliminate mutable global application state unless it is a documented cache.

### Phase 3 completion gate

Phase 3 is not complete while any report finding remains open, especially any finding classified CRITICAL or HIGH. Required exit checks:

- No fat route callback remains: re-read every route module and confirm it has no validation, ORM calls, serialization loops, or business workflow.
- No bare or broad exception handling remains in route/controller/service code. Repeated catch blocks must be replaced by typed exceptions plus centralized middleware.
- Re-run all report findings; update the finding-to-change evidence. CRITICAL and HIGH findings must be resolved, with source evidence and passing tests; justified exclusions are forbidden for unresolved CRITICAL/HIGH security or architecture findings.
- Search the application source for `except:`, `except Exception`, route-level DB access, direct request/response objects outside controllers, and print-based error handling.
- If this gate fails, continue Phase 3 or stop as explicitly blocked; never claim completion or print a clean audit while CRITICAL/HIGH remains.

## Safety rules

- Never reset, expose, or mutate production databases.
- Never log secrets, passwords, card numbers, or full exception internals to users.
- Preserve endpoints unless they are unsafe and the user explicitly approves removal.
- For a destructive or high-risk operation, require separate confirmation.
- Exact line numbers refer to the pre-refactor source for report findings and must not be invented.
