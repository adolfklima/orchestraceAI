# Gotchas - Claude Failure Points

> **This file is self-improving.** After each session where Claude made a mistake,
> add the failure pattern here. This becomes highest-signal content for future sessions.

## Python / FastAPI

### ❌ Async Session vs Sync Session
**Wrong:**
```python
from sqlalchemy.orm import Session
def get_db():
    db = Session()  # SYNC - will block!
```

**Right:**
```python
from sqlalchemy.ext.asyncio import AsyncSession
async def get_db():
    async with async_session() as session:
        yield session
```

### ❌ Pydantic v2 Config
**Wrong:**
```python
class Config:
    orm_mode = True  # v1 syntax, deprecated
```

**Right:**
```python
model_config = ConfigDict(from_attributes=True)  # v2
```

### ❌ 404 Check Order
**Wrong:**
```python
return await db.get(Item, id)  # Returns None, no error
```

**Right:**
```python
item = await db.get(Item, id)
if not item:
    raise HTTPException(404, "Item not found")
return item
```

---

## JavaScript / TypeScript

### ❌ await in forEach
**Wrong:**
```javascript
items.forEach(async (item) => {
    await processItem(item);  // Doesn't wait!
});
```

**Right:**
```javascript
await Promise.all(items.map(item => processItem(item)));
// or: for (const item of items) { await processItem(item); }
```

### ❌ Optional chaining with nullish coalescing
**Wrong:**
```javascript
const name = user?.profile?.name || "Anonymous";  // "" is falsy!
```

**Right:**
```javascript
const name = user?.profile?.name ?? "Anonymous";  // Only null/undefined
```

---

## Docker

### ❌ COPY before npm install
**Wrong:**
```dockerfile
COPY . .
RUN npm install  # Busts cache on every file change
```

**Right:**
```dockerfile
COPY package*.json ./
RUN npm install
COPY . .  # Now only code changes bust this layer
```

### ❌ Running as root
**Wrong:**
```dockerfile
CMD ["node", "app.js"]  # Runs as root
```

**Right:**
```dockerfile
USER node
CMD ["node", "app.js"]
```

---

## Git

### ❌ Committing secrets
**Pattern to catch:**
```
password=, secret=, api_key=, token=, AWS_SECRET
```

**Prevention:** PreToolUse hook + `.gitignore` for `.env*`

### ❌ Large commits without tests
**Pattern:** Commits with 10+ files changed and no test files

**Prevention:** Stop hook validates test coverage

---

## Database / Migrations

### N+1 Queries in Async SQLAlchemy
**Wrong:**
```python
users = await db.execute(select(User))
for user in users.scalars():
    posts = user.posts  # Lazy load fails in async!
```

**Right:**
```python
users = await db.execute(
    select(User).options(selectinload(User.posts))
)
```

### Alembic Multiple Heads
**Wrong:** Creating migrations on separate branches without merging
**Right:** Run `alembic heads` regularly, merge with `alembic merge`

---

## Testing

### Async Fixture Wrong Decorator
**Wrong:**
```python
@pytest.fixture  # Missing asyncio support
async def client():
    ...
```

**Right:**
```python
@pytest_asyncio.fixture
async def client():
    ...
```

### Test Isolation Leak
**Wrong:** Committing test data to shared database
**Right:** Use transaction rollback in fixtures (`await session.rollback()`)

---

## CI/CD

### Secrets in Workflow Logs
**Wrong:** `echo ${{ secrets.API_KEY }}` (logs the secret)
**Right:** Use secrets only in `env:` blocks, never in `run:` echo commands

---

## Adding New Gotchas

When Claude makes a mistake:

1. Identify the pattern (what went wrong)
2. Add a section here with:
   - ❌ Wrong example (what Claude did)
   - ✅ Right example (what it should have done)
   - Brief explanation of why
3. Link from relevant skill if applicable

This file should be read by Claude at session start for any coding task.

---

## Security (RAPTOR Integration)

### ❌ Assuming ORM Prevents SQLi
**Wrong:**
```python
# "It's an ORM, it's safe" - WRONG
User.objects.raw(f"SELECT * FROM users WHERE name = '{name}'")
```

**Right:**
```python
# Always parameterize, even in ORM
User.objects.raw("SELECT * FROM users WHERE name = %s", [name])
# Or better: User.objects.filter(name=name)
```

### ❌ Trusting Single Sanitization
**Wrong:**
```python
# Only checking one path
if request.method == "POST":
    data = sanitize(request.form["data"])
# GET path bypasses sanitization!
```

**Right:**
```python
# Sanitize at the point of use, not input
def render_output(data):
    return escape(data)  # Always escape on output
```

### ❌ Hardcoded Secrets in "Safe" Places
**Wrong:**
```python
# "It's a test file, it's fine"
TEST_API_KEY = "sk_live_abc123"  # REAL KEY IN TEST!
```

**Right:**
```python
TEST_API_KEY = os.getenv("TEST_API_KEY", "sk_test_fake")
# Or use fixtures/mocks
```

### ❌ Shell=True in Subprocess
**Wrong:**
```python
subprocess.run(f"grep {pattern} {file}", shell=True)
```

**Right:**
```python
subprocess.run(["grep", pattern, file], shell=False)
```

### ❌ Pickle for Untrusted Data
**Wrong:**
```python
data = pickle.loads(request.body)  # RCE!
```

**Right:**
```python
data = json.loads(request.body)  # Safe
```

### ❌ Path Traversal via Join
**Wrong:**
```python
path = os.path.join(UPLOAD_DIR, filename)  # ../../../etc/passwd still works!
```

**Right:**
```python
path = os.path.realpath(os.path.join(UPLOAD_DIR, filename))
if not path.startswith(os.path.realpath(UPLOAD_DIR)):
    raise ValueError("Path traversal detected")
```

### ❌ SSRF via User-Controlled URLs
**Wrong:**
```python
response = requests.get(user_provided_url)  # Can hit internal services!
```

**Right:**
```python
# Validate URL against allowlist
parsed = urlparse(user_provided_url)
if parsed.hostname not in ALLOWED_HOSTS:
    raise ValueError("Host not allowed")
# Also block internal IPs: 127.0.0.1, 169.254.169.254, 10.x, 192.168.x
```

### ❌ Missing Rate Limiting
**Wrong:**
```python
@app.post("/login")
def login(creds: Credentials):
    return authenticate(creds)  # Unlimited attempts!
```

**Right:**
```python
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)

@app.post("/login")
@limiter.limit("5/minute")
def login(creds: Credentials):
    return authenticate(creds)
```
