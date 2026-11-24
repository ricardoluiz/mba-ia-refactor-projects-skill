# Architecture Audit Report Template

```markdown
# Architecture Audit Report

**Project:** `<name>`
**Stack:** `<language> + <framework>`
**Files analyzed:** `<count>`
**Approximate LOC:** `<LOC>`
**Audit date:** `<YYYY-MM-DD>`

## Summary

CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <Title>
- **File:** `<path>:<start>-<end>`
- **Description:** <actionable root problem>
- **Impact:** <why it matters>
- **Recommendation:** <specific fix>

<!-- Repeat, ordered CRITICAL → HIGH → MEDIUM → LOW -->

## Deprecated APIs

- `<API>` at `<path>:<line>` — replace with `<modern equivalent>`; or `No deprecated API detected with evidence available.`

## Phase 2 status

**Proceed with refactoring:** Requires explicit user confirmation (`y` / affirmative).

**Total:** <n> findings
```

Rules:
- One finding has exact file and pre-refactor line range.
- Use relative paths from project root.
- Never infer line numbers; use actual source lines.
- Sort by severity and then file path/line.
- Keep descriptions concise and evidence-based.
- Save file to the repository `reports/audit-project-N.md` (root challenge workspace) and/or the project-local report path requested.
