# Refactoring Playbook

## 1. Hardcoded configuration

Before:
```python
app.config['SECRET_KEY'] = 'hardcoded-secret'
```

After:
```python
from config.settings import Settings
app.config.from_object(Settings)
```

Also load `SECRET_KEY = os.getenv('SECRET_KEY', ...)` in development; production must require a secret.

## 2. Parameterized SQL

Before:
```python
cursor.execute("SELECT * FROM users WHERE email = '" + email + "'")
```

After:
```python
cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
```

Node equivalent: `db.get(sql, [email], callback)` or a promise wrapper.

## 3. God file split

Before: one file contains DB schema, routes, validation, and notifications.

After:
```text
config/settings.py
models/user.py
controllers/user_controller.py
routes/user_routes.py
middlewares/error_handler.py
app.py
```

Move route definitions, persistence, and use-case orchestration independently.

## 4. Fat controller

Before:
```javascript
app.post('/checkout', async (req, res) => { /* parse, SQL, payment, insert */ });
```

After:
```javascript
router.post('/checkout', checkoutController.checkout);
// controller invokes CheckoutService and maps domain errors to HTTP
```

## 5. Password hashing

Before:
```python
hashlib.md5(password.encode()).hexdigest()
```

After:
```python
from werkzeug.security import generate_password_hash, check_password_hash
password_hash = generate_password_hash(password)
```

Use `bcrypt`/`argon2`/`scrypt` where the framework ecosystem provides it.

## 6. Mutable global state

Before:
```javascript
let globalCache = {};
module.exports = { globalCache };
```

After:
```javascript
class Cache { constructor() { this.store = new Map(); } }
module.exports = Cache;
```

Prefer dependency injection or a framework cache, never shared mutable domain state.

## 7. Transaction and rollback

Before:
```python
cursor.execute('INSERT ...')
cursor.execute('UPDATE ...')
# no rollback/commit management
```

After:
```python
try:
    cursor.execute('INSERT ...')
    cursor.execute('UPDATE ...')
    db.commit()
except Exception:
    db.rollback()
    raise
```

## 8. N+1 replacement

Before:
```python
for order in orders:
    cursor.execute('SELECT * FROM items WHERE order_id = ?', (order.id,))
```

After:
```python
rows = cursor.execute('SELECT * FROM items WHERE order_id IN (?, ?)', ids).fetchall()
```

Or ORM eager loading: `selectinload`/`joinedload`.

## 9. Centralized errors

Before:
```python
try:
    ...
except Exception as e:
    print(e)
    return {'error': str(e)}, 500
```

After:
```python
@app.errorhandler(AppError)
def handle_app_error(error):
    return jsonify({'error': error.message}), error.status
```

## 10. Callback complexity

Before: nested `db.get`, `db.run`, and `db.all` callbacks.

After: promise/async wrapper around the database and `async/await` in controller/service methods; return one JSON response.

## 11. Deprecated APIs

Before:
```python
datetime.utcnow()
```

After:
```python
from datetime import datetime, timezone
datetime.now(timezone.utc)
```

Replace only APIs supported by an evidence-backed modern equivalent. Do not perform speculative framework major upgrades.

## 12. Unsafe admin endpoint

Before: unauthenticated arbitrary SQL/reset route.

After: remove arbitrary SQL; require authorization for reset/admin; isolate reset in a test/development-only command or service.

## 13. Real authentication

Before:
```python
return {'token': f'fake-jwt-token-{user.id}'}
```

After:
```python
payload = {'sub': str(user.id), 'role': user.role, 'exp': ...}
token = sign_token(payload)
```

Require a cryptographically signed token or server-side session. Load the signing key from environment configuration, set an expiration, validate signature/claims on every protected route, and never derive authorization from an arbitrary string containing a user ID. Protected mutation and report routes must return 401/403 when credentials are missing or invalid.

## 14. Payment provider delegation

Before:
```javascript
if (!card.startsWith('4')) return res.status(400).send('Pagamento recusado');
```

After:
```javascript
const authorization = await paymentProvider.authorize({ paymentMethodToken, amount });
if (authorization.status !== 'PAID') return res.status(400).send('Pagamento recusado');
```

Never use card prefixes or card numbers as authorization decisions. Pass a token/payment method ID to an injectable provider, persist only provider payment IDs/status, and never log raw card numbers, CVV, gateway secrets, or complete provider responses.

## 15. Fat route to controller/service

Before:
```python
@task_bp.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400
    task = Task(title=data['title'])
    db.session.add(task)
    try:
        db.session.commit()
    except:
        db.session.rollback()
        return jsonify({'error': 'Erro interno'}), 500
    return jsonify(task.to_dict()), 201
```

After:
```python
# routes/task_routes.py — transport only
@task_bp.route('/tasks', methods=['POST'])
@require_auth
def create_task():
    return task_controller.create(request.get_json(silent=True))

# controllers/task_controller.py — HTTP adaptation only
class TaskController:
    def create(self, payload):
        task = self.service.create(payload)
        return jsonify(task.to_dict()), 201

# services/task_service.py — validation and use-case workflow
class TaskService:
    def create(self, payload):
        if not payload:
            raise ValidationError('Dados inválidos')
        if len(payload.get('title', '')) < 3:
            raise ValidationError('Título muito curto')
        return self.repository.create(payload)
```

Route modules must not contain ORM calls, loops for serialization, domain decisions, transaction management, or `try/except` blocks. Controllers should not own persistence. Repositories/models own database operations and services own the business workflow.

## 16. Typed exceptions and centralized handling

Before:
```python
try:
    db.session.commit()
except:
    db.session.rollback()
    return {'error': 'Erro interno'}, 500
```

After:
```python
# services/errors.py
class AppError(Exception):
    status = 400
    code = 'application_error'

class ValidationError(AppError):
    status = 400

class NotFoundError(AppError):
    status = 404

class ConflictError(AppError):
    status = 409

# centralized middleware
@app.errorhandler(AppError)
def handle_app_error(error):
    return jsonify({'error': error.message, 'code': error.code}), error.status
```

Repository/infrastructure code may catch only specific exceptions (for example, SQLAlchemy integrity/statement errors), roll back, and translate them to a typed domain exception. Route, controller, and service code must not catch unknown exceptions or return framework error payloads directly. The generic 500 handler logs a safe diagnostic identifier/message and never returns secrets or raw exception text.
