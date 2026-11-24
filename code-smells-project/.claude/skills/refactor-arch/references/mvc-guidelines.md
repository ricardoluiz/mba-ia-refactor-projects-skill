# MVC Target Architecture

Adapt names to the framework, but preserve responsibilities.

## Entry point / composition root

- Creates framework app/server and initializes configuration and database.
- Registers routes and centralized error handling.
- Contains no business rules or SQL.

## Models / repositories

- Represent domain entities and persist/query data.
- Encapsulate parameterized SQL or ORM operations and transactions.
- Do not import HTTP framework request/response objects.
- Do not expose password hashes or secrets in public dictionaries.

## Views / routes

- Map HTTP methods and paths to controller functions.
- Parse request context and select status/response format.
- No complex validation/SQL/notifications beyond framework-level parsing.
- For non-HTTP frameworks, the view layer is the transport/UI adapter.

## Controllers

- Coordinate one application use case per method.
- Validate inputs using shared validators where practical.
- Invoke model/repository and service methods.
- Translate domain results/exceptions into transport responses.
- Avoid direct low-level SQL and framework route registration.

## Services

- Optional domain/application layer for workflows shared across controllers.
- Notification, payment, reporting, or orchestration belongs here when it is not entity persistence.

## Configuration and middleware

- Environment variables and safe defaults live in `config/`.
- Authentication, CORS, errors, and request correlation live in middleware.
- Centralize 400/404/409/500 handling and do not leak stack traces.

## Minimum target structure

```text
config/
models/
controllers/
views/             # or routes/
middlewares/
app.py | src/app.js
```

Existing framework conventions may be kept (for Flask Blueprints, Express routers) while ensuring this role separation.
