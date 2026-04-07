# Vulnerability Taxonomy

Canonical reference for all security skills and commands.

## Vulnerability Types

| CWE | Vulnerability | Exploit Technique | Remediation | Complexity |
|-----|--------------|-------------------|-------------|------------|
| CWE-89 | SQL Injection | UNION, blind, time-based | Parameterized queries | MEDIUM |
| CWE-79 | XSS | DOM manipulation, cookie theft | Output encoding (markupsafe) | LOW-MEDIUM |
| CWE-78 | Command Injection | Shell payload | subprocess + shlex.quote, shell=False | LOW |
| CWE-22 | Path Traversal | File read/write | realpath + startswith check | LOW |
| CWE-502 | Insecure Deserialization | Gadget chain | json.loads instead of pickle | HIGH |
| CWE-918 | SSRF | Protocol smuggling | URL allowlist + IP validation | MEDIUM |
| CWE-611 | XXE | Entity expansion | Disable external entities | LOW |
| CWE-287 | Broken Authentication | Credential stuffing, bypass | MFA, rate limiting, secure sessions | MEDIUM |
| CWE-639 | IDOR | Direct object reference | Authorization checks per-resource | LOW |
| CWE-16 | Security Misconfiguration | Default creds, debug mode | Security hardening checklist | LOW |

## Remediation Patterns

### Parameterized Query (SQLi fix)
```python
query = "SELECT * FROM users WHERE id = %s"
cursor.execute(query, (user_id,))
```
Note: `%s` for psycopg2/MySQL, `?` for sqlite3. Always use DB-driver-specific placeholder.

### Output Encoding (XSS fix)
```python
from markupsafe import escape
return f"<div>{escape(user_input)}</div>"
```

### Safe Command Execution (Command Injection fix)
```python
import shlex, subprocess
subprocess.run(["ping", "-c", "4", shlex.quote(host)], shell=False)
```

### Path Validation (Path Traversal fix)
```python
path = os.path.realpath(os.path.join(UPLOAD_DIR, filename))
if not path.startswith(os.path.realpath(UPLOAD_DIR) + os.sep):
    raise ValueError("Invalid path")
```

### URL Validation (SSRF fix)
```python
from urllib.parse import urlparse
import ipaddress

def is_safe_url(url):
    parsed = urlparse(url)
    if parsed.hostname in ALLOWED_HOSTS:
        return True
    try:
        ip = ipaddress.ip_address(parsed.hostname)
        return ip.is_global
    except ValueError:
        return False
```

### Safe Deserialization
```python
import json
data = json.loads(user_input)  # Never use pickle for untrusted input
```
