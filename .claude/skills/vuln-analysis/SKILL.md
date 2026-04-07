---
name: vuln-analysis
description: >
  Vulnerability analysis patterns for web, API, and code security.
  Triggers: vulnerability, security issue, CVE, CWE, injection, XSS, SQLi.
---

# Vulnerability Analysis Skill

## Quick Reference

### Severity Classification
| CVSS | Severity | Response Time |
|------|----------|---------------|
| 9.0+ | CRITICAL | Immediate |
| 7.0-8.9 | HIGH | 24 hours |
| 4.0-6.9 | MEDIUM | 1 week |
| 0.1-3.9 | LOW | Next sprint |

### Vulnerability Taxonomy
See `../shared/vuln-taxonomy.md` for the canonical vulnerability type table with CWEs, exploit techniques, and remediation patterns.

### Ethics
See `../shared/ethics.md` for security testing guidelines.

### Quick Semgrep Commands
```bash
# All security rules
semgrep --config auto --severity ERROR,WARNING .

# Specific category
semgrep --config p/owasp-top-ten .
semgrep --config p/secrets .
semgrep --config p/sql-injection .
```

## Gotchas

1. **Framework magic** - Don't assume ORM prevents SQLi (raw queries still vulnerable)
2. **Partial sanitization** - Check if ALL paths sanitize, not just main flow
3. **Type coercion** - `==` vs `===` in JS, type juggling in PHP
4. **Encoding layers** - Double encoding bypasses single decode

## For Details
- Attack patterns: `references/attack-patterns.md`
- Semgrep rules: `references/semgrep-rules.md`
- Validation scripts: `scripts/validate_finding.py`
