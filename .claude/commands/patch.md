---
name: patch
description: >
  Generate secure patches for identified vulnerabilities.
  Use for: fixing security issues, hardening code, remediation.
  Triggers: fix vulnerability, patch, secure, remediate.
---

# Security Patch Generation Command

Generate secure, tested patches for vulnerabilities.

## Patch Principles

1. **Minimal change** - Fix the bug, don't refactor
2. **Defense in depth** - Multiple layers of protection
3. **Preserve functionality** - Don't break existing behavior
4. **Test coverage** - Include regression tests

## Common Vulnerability Patches

### SQL Injection → Parameterized Queries

```python
# VULNERABLE
def get_user(username):
    query = f"SELECT * FROM users WHERE username = '{username}'"
    return db.execute(query)

# PATCHED
def get_user(username):
    query = "SELECT * FROM users WHERE username = ?"
    return db.execute(query, (username,))
```

### XSS → Output Encoding

```python
# VULNERABLE
def render_comment(comment):
    return f"<div>{comment}</div>"

# PATCHED
from markupsafe import escape

def render_comment(comment):
    return f"<div>{escape(comment)}</div>"
```

### Command Injection → Input Validation + Subprocess

```python
# VULNERABLE
import os
def ping(host):
    os.system(f"ping -c 4 {host}")

# PATCHED
import subprocess
import re

def ping(host):
    # Validate input
    if not re.match(r'^[\w.-]+$', host):
        raise ValueError("Invalid hostname")
    
    # Use subprocess with list args (no shell)
    result = subprocess.run(
        ['ping', '-c', '4', host],
        capture_output=True,
        text=True,
        timeout=30
    )
    return result.stdout
```

### Path Traversal → Path Canonicalization

```python
# VULNERABLE
def read_file(filename):
    path = f"/uploads/{filename}"
    return open(path).read()

# PATCHED
import os

UPLOAD_DIR = "/uploads"

def read_file(filename):
    # Resolve to absolute path
    path = os.path.realpath(os.path.join(UPLOAD_DIR, filename))
    
    # Verify it's within allowed directory
    if not path.startswith(os.path.realpath(UPLOAD_DIR)):
        raise ValueError("Path traversal detected")
    
    return open(path).read()
```

### Insecure Deserialization → Safe Alternatives

```python
# VULNERABLE
import pickle
def load_session(data):
    return pickle.loads(data)

# PATCHED
import json
def load_session(data):
    return json.loads(data)  # JSON is safe

# Or with validation for pickle
import pickle
import hmac

SECRET_KEY = os.environ['SESSION_SECRET']

def load_session_secure(data, signature):
    # Verify HMAC first
    expected_sig = hmac.new(SECRET_KEY.encode(), data, 'sha256').hexdigest()
    if not hmac.compare_digest(signature, expected_sig):
        raise ValueError("Invalid signature")
    return pickle.loads(data)
```

## Patch Output Format

```markdown
## Security Patch: SQL Injection in user_service.py

### Vulnerability
- **Type**: SQL Injection (CWE-89)
- **Location**: user_service.py:45
- **Severity**: CRITICAL

### Changes

```diff
--- a/user_service.py
+++ b/user_service.py
@@ -43,7 +43,8 @@ def get_user(username):
-    query = f"SELECT * FROM users WHERE username = '{username}'"
-    return db.execute(query)
+    query = "SELECT * FROM users WHERE username = %s"
+    return db.execute(query, (username,))
```

### Regression Test

```python
def test_sqli_prevented():
    # This should not return any users
    malicious_input = "' OR '1'='1"
    result = get_user(malicious_input)
    assert result is None
```

### Verification
- [ ] Patch applied successfully
- [ ] Existing tests pass
- [ ] New regression test passes
- [ ] Manual verification completed
```

## Patch Output Location

```
out/patches/
├── sqli_001.patch    # Git diff format
├── sqli_001.md       # Documentation
└── sqli_001_test.py  # Regression test
```

## Patch Workflow

1. Analyze vulnerability root cause
2. Generate minimal fix
3. Create regression test
4. Apply and verify
5. Document changes

## After Patching

1. Run full test suite
2. Run `/scan` again to verify fix
3. Update CHANGELOG
4. Create commit with conventional message: `fix(security): patch SQL injection in user_service`
