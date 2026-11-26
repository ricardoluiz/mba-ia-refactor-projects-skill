# Anti-pattern Catalog

Use exact pre-refactor line ranges. Prefer one finding per root problem; split independent locations.

## CRITICAL

1. **Hardcoded credentials/secrets** — secret key, database password, API key, private token, or SMTP password in source/config. Detection: assignment or string matching `key`, `password`, `secret`, `token`, `Bearer`, `live_`, connection credentials.
2. **Injection** — user input concatenated into SQL/NoSQL/template/shell. Detection: `execute("..." + variable)`, f-string SQL, string interpolation in shell commands.
3. **God class/god method/god file** — DB, routing, validation, formatting, and business logic in one component; very large file or class. Severity also depends on domain concentration.
4. **Unsafe exposure/destructive admin operation** — unauthenticated arbitrary SQL/reset, sensitive password fields in responses, card data logging. Detection: `/admin` mutation, raw SQL endpoint, secret or password in JSON/log.
5. **Fake authentication** — login emits an unsigned, ID-derived, or otherwise unverifiable credential and protected routes do not verify it. Detection: `fake-jwt-token-*`, Bearer strings without signature/claim validation, or authorization based on a user ID string. Require signed/session authentication with expiration and protected-route verification.

## HIGH

6. **Weak password/crypto** — plain text passwords, MD5/SHA1 for passwords, custom Base64 hash loops, unsalted hashing. Recommend Argon2id/bcrypt/scrypt/PBKDF2.
7. **Mutable global state / hidden coupling** — shared mutable cache, singleton state, module global connection, or business state accessed throughout. Detection: module-level dictionaries/objects, global counters, direct `this.db`/global DB in handlers.
8. **Fat controller / mixed concerns** — HTTP parsing plus validation plus DB queries plus notification/reporting in route handlers. Detection: route callback spans SQL, loops, and business decisions.
9. **Deprecated or unsafe API** — framework/runtime API known obsolete (examples: Flask `app.run(debug=True)` for production, Express versions not supported, Node `http` callback patterns, SQLAlchemy `Query.get()`; Java `Properties#getProperty` is not deprecated by itself). Identify exact replacement and maintainability/security reason.

## MEDIUM

10. **N+1/query loop** — database call per parent, nested queries in loops, repeated `User.query.get` or cursor query for every item.
11. **Missing transaction/rollback** — multi-table writes without one transaction or lacking rollback on failure.
12. **Missing/weak input validation** — route parameters, content types, numeric ranges, JSON shape, enums, or date parsing absent/duplicated.
13. **Duplicated logic** — repeated status/priority/date/serialization logic across handlers.
14. **Callback/listener complexity** — deeply nested asynchronous callbacks or races; recommend async/await/promises or framework-native abstractions.

## LOW

15. **Magic numbers/strings** — repeated limits, statuses, prices, thresholds, ports, and configuration in source.
16. **Poor naming/debug noise** — vague names (`data`, `u`, `e`, `badCrypto`) or debug prints/logs that leak behavior.
17. **No central error handling** — duplicated `try/except` or bare exception handling without framework error middleware.

## Deprecated API examples

- Python `datetime.utcnow()` → timezone-aware `datetime.now(timezone.utc)`.
- Flask `before_first_request` / old SQLAlchemy `Query.get()` patterns → documented supported equivalents.
- Node Express 4 is not inherently deprecated; do not report it as deprecated solely from a package version. Report APIs only when evidence is supported and replacement is known.
- `MD5`/`Base64` are cryptographically insecure algorithms, not merely deprecated APIs.

Do not invent a framework deprecated warning; state not applicable if no evidence exists.
