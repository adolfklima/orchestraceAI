---
name: patch-gen
description: >
  Security patch generation with regression tests.
  Triggers: patch, fix, remediation, secure, harden.
---

# Security Patch Generation Skill

## Quick Reference

### Remediation Patterns
See `../shared/vuln-taxonomy.md` for the canonical before/after code examples for all vulnerability types (SQLi, XSS, Command Injection, Path Traversal, SSRF, Deserialization).

### Patch Structure
```
## Patch: [VULN-ID]

### Summary
[One line description]

### Files Changed
- `path/to/file.py` (lines X-Y)

### Diff
\`\`\`diff
- vulnerable code
+ patched code
\`\`\`

### Regression Test
\`\`\`python
def test_vuln_id_fixed():
    # Test that exploit no longer works
    malicious_input = "'; DROP TABLE users; --"
    result = vulnerable_function(malicious_input)
    assert "DROP" not in result
    
def test_vuln_id_normal_operation():
    # Test that normal functionality preserved
    normal_input = "valid_user_123"
    result = vulnerable_function(normal_input)
    assert result == expected_output
\`\`\`

### Deployment Notes
- [ ] Requires database migration: NO
- [ ] Breaking API change: NO
- [ ] Performance impact: NEGLIGIBLE
```

## Patch Checklist
- [ ] Addresses root cause, not symptom
- [ ] Minimal change (reduces review burden)
- [ ] Includes regression test
- [ ] Doesn't break existing functionality
- [ ] Documents any API changes
- [ ] Updates dependencies if needed

## Gotchas

1. **Partial fix** - Ensure ALL code paths are patched, not just the obvious one
2. **Copy-paste vulnerabilities** - Search for similar patterns elsewhere in codebase
3. **Test coverage** - Patch without test = future regression
4. **Dependency updates** - Check for breaking changes in security updates

## For Details
- Secure coding patterns: `references/secure-patterns.md`
- Testing strategies: `references/security-tests.md`
