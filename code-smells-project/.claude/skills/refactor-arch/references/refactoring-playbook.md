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
```javascript
router.post('/checkout', async (req, res) => {
  const data = req.body;
  db.run('INSERT ...', [data.value]);
  return res.json({ ok: true });
});
```

After:
```javascript
// route: transport only
router.post('/checkout', checkoutController.checkout);

// controller: HTTP adaptation only
async checkout(req, res, next) {
  try { res.json(await checkoutService.checkout(req.body)); }
  catch (error) { next(error); }
}

// service: validation and business workflow
async checkout(payload) { /* validate, orchestrate, call repository */ }
```

Route/controller callbacks must not execute SQL directly, serialize domain collections, implement business decisions, or catch unknown errors. Put persistence in repositories/models and orchestration in services.

## 16. Typed errors and centralized handling

Before:
```javascript
try { await db.run(sql); }
catch (error) { res.status(500).json({ error: error.message }); }
```

After:
```javascript
class ValidationError extends Error { status = 400; }
class NotFoundError extends Error { status = 404; }

app.use((error, req, res, next) => {
  res.status(error.status || 500).json({
    error: error.publicMessage || 'Erro interno'
  });
});
```

At infrastructure boundaries catch only known database/provider errors, roll back or compensate, then translate them to typed domain errors. Do not expose raw exception text or broad-catch directly in route responses. Python and JavaScript implementations follow the same responsibility and translation rules.
