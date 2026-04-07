# Secure Coding Patterns

## Input Validation

### Allowlist Over Denylist
```python
# ❌ Denylist (bypassable)
if "<script>" not in user_input:
    process(user_input)

# ✅ Allowlist
import re
if re.match(r'^[a-zA-Z0-9_-]+$', user_input):
    process(user_input)
```

### Type Validation
```python
# ❌ Implicit conversion
user_id = request.args.get('id')
User.query.get(user_id)

# ✅ Explicit validation
from pydantic import BaseModel, conint

class UserRequest(BaseModel):
    id: conint(gt=0)

validated = UserRequest(id=request.args.get('id'))
User.query.get(validated.id)
```

## Output Encoding

### Context-Aware Encoding
```python
# HTML context
from markupsafe import escape
html_output = f"<div>{escape(user_input)}</div>"

# URL context
from urllib.parse import quote
url = f"/search?q={quote(user_input)}"

# JavaScript context
import json
js_output = f"var data = {json.dumps(user_input)};"

# SQL context - use parameterized queries
cursor.execute("SELECT * FROM users WHERE name = %s", (user_input,))
```

## Authentication

### Password Storage
```python
# ❌ Plain text or weak hash
password_hash = hashlib.md5(password).hexdigest()

# ✅ Modern password hashing
from argon2 import PasswordHasher
ph = PasswordHasher()
password_hash = ph.hash(password)

# Verification
try:
    ph.verify(password_hash, provided_password)
except argon2.exceptions.VerifyMismatchError:
    raise AuthenticationError("Invalid password")
```

### Session Management
```python
# ✅ Secure session configuration
app.config.update(
    SESSION_COOKIE_SECURE=True,      # HTTPS only
    SESSION_COOKIE_HTTPONLY=True,    # No JS access
    SESSION_COOKIE_SAMESITE='Lax',   # CSRF protection
    PERMANENT_SESSION_LIFETIME=3600,  # 1 hour
)
```

## Authorization

### Always Check Server-Side
```python
# ❌ Client-side only check
# if user.role == 'admin' in JavaScript...

# ✅ Server-side enforcement
@app.route('/admin/users')
@require_role('admin')
def admin_users():
    return User.query.all()

def require_role(role):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if current_user.role != role:
                abort(403)
            return f(*args, **kwargs)
        return decorated
    return decorator
```

### Resource Ownership
```python
# ❌ No ownership check
@app.route('/api/documents/<id>')
def get_document(id):
    return Document.query.get(id)

# ✅ Ownership verification
@app.route('/api/documents/<id>')
def get_document(id):
    doc = Document.query.get_or_404(id)
    if doc.owner_id != current_user.id:
        abort(403)
    return doc
```

## File Operations

### Path Traversal Prevention
```python
import os

# ❌ Direct path join
path = os.path.join(UPLOAD_DIR, filename)

# ✅ Validate resolved path
def safe_path(base_dir, filename):
    # Resolve to absolute path
    requested = os.path.realpath(os.path.join(base_dir, filename))
    base = os.path.realpath(base_dir)
    
    # Check if resolved path is under base
    if not requested.startswith(base + os.sep):
        raise ValueError("Path traversal detected")
    
    return requested
```

## Cryptography

### Use Standard Libraries
```python
# ❌ Custom crypto
def encrypt(data, key):
    return bytes([a ^ b for a, b in zip(data, cycle(key))])

# ✅ Standard library
from cryptography.fernet import Fernet
key = Fernet.generate_key()
cipher = Fernet(key)
encrypted = cipher.encrypt(data)
```

### Secure Random
```python
# ❌ Predictable
import random
token = ''.join(random.choices('abcdef0123456789', k=32))

# ✅ Cryptographically secure
import secrets
token = secrets.token_hex(32)
```

## Error Handling

### Don't Leak Information
```python
# ❌ Detailed errors
except Exception as e:
    return {"error": str(e), "traceback": traceback.format_exc()}

# ✅ Generic errors to user, detailed logs internal
except Exception as e:
    logger.exception("Operation failed")
    return {"error": "An error occurred"}, 500
```
