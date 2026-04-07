---
name: scan
description: >
  Security vulnerability scanning using Semgrep, CodeQL, and LLM analysis.
  Use for: code audits, pre-deploy security checks, vulnerability hunting.
  Triggers: security scan, find vulnerabilities, audit code.
---

# Security Scan Command

Comprehensive security scanning with multiple engines.

## Quick Scan
```bash
# Semgrep quick scan
semgrep scan --config auto --severity ERROR,WARNING .

# With secrets detection
semgrep scan --config auto --config p/secrets .
```

## Deep Scan (with CodeQL)
```bash
# Create CodeQL database
codeql database create codeql-db --language=python

# Run security queries
codeql database analyze codeql-db \
  codeql/python-queries:codeql-suites/python-security-extended.qls \
  --format=sarif-latest \
  --output=results.sarif
```

## LLM-Enhanced Analysis

After tool scan completes:
1. Load `tiers/analysis-guidance.md`
2. Apply adversarial prioritization formula
3. Identify attack chains
4. Generate exploitation scenarios

## Scan Profiles

| Profile | Tools | Use Case |
|---------|-------|----------|
| quick | Semgrep only | Pre-commit check |
| standard | Semgrep + LLM | Regular audit |
| deep | Semgrep + CodeQL + LLM | Pre-release |
| secrets | Semgrep secrets rules | Credential leak check |

## Output Format

```markdown
## Security Scan Results

**Scanned**: /path/to/code
**Duration**: 45 seconds
**Findings**: 12 (3 critical, 5 high, 4 medium)

### Critical Findings

#### 1. SQL Injection (CWE-89)
- **File**: api/users.py:45
- **Confidence**: HIGH
- **Attack**: Unauthenticated data exfiltration
- **Fix**: Use parameterized queries

[Details...]

### Attack Chains

1. SQLi → credential dump → privilege escalation
2. XSS → session hijack → account takeover

### Recommended Actions
1. Fix critical findings immediately
2. Run `/exploit` to validate top findings
3. Run `/patch` to generate fixes
```

## Post-Scan Actions

After scan, offer:
1. `/exploit [finding-id]` - Generate PoC
2. `/patch [finding-id]` - Generate fix
3. `Use Mark Dowd persona` - Deep dive analysis
4. Export SARIF/JSON for CI integration

## Integration with Hooks

The `pre_pr_check.sh` hook can run quick scan automatically:
```bash
# In pre_pr_check.sh
semgrep scan --config auto --severity ERROR --error .
```
