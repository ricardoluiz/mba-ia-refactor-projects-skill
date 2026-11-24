# Project Analysis Heuristics

## Detect stack

- Read manifest and lock/build files before source files.
- Python: `pyproject.toml`, `requirements.txt`, Pipfile, Flask/Django/FastAPI imports.
- JavaScript/TypeScript: `package.json`, `pnpm-lock.yaml`, `yarn.lock`, `package-lock.json`; Express via `express()`, Nest via decorators/modules, Koa via `koa`.
- Java: Maven/Gradle; .NET: `.csproj`; Ruby: Gemfile; Go: `go.mod`; PHP: `composer.json`.
- Record framework version when declared. Never claim a version that is absent.

## Detect database

Look for SQLAlchemy/ORM, sqlite3, PostgreSQL/MySQL clients, MongoDB, Redis, Prisma, migrations, schemas, and SQL strings. Record engine and table/collection names found in CREATE statements or models.

## Map architecture

Count source files, excluding dependencies, caches, build output, generated code, databases, and skill files. Approximate LOC from source files.

For each file classify:
- entry/composition root
- configuration
- model/data access
- controller/business workflow
- view/route
- middleware/error handling
- service/utility

## Domain heuristics

Infer domain from route names, entities, README, seed data, and database tables. Describe the domain concisely; do not invent features.

## Required Phase 1 output

```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <language + version if known>
Framework:     <framework + version if known>
Runtime:       <runtime/package manager if known>
Dependencies:  <notable direct dependencies>
Domain:        <domain>
Database:      <database/type>
Architecture:  <summary>
Source files:  <count> files analyzed | ~<LOC> LOC
Entry point:   <path>
DB entities:   <tables/collections>
Routes:        <main route groups or count>
================================
```
