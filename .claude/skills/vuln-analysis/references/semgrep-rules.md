# Semgrep Rules Reference

## Quick Commands
```bash
# Auto-detect and scan
semgrep scan --config auto .

# Security-focused scan
semgrep scan --config "p/security-audit" .

# Multiple rulesets
semgrep scan --config auto --config "p/secrets" --config "p/owasp-top-ten" .

# Output formats
semgrep scan --config auto --json -o results.json .
semgrep scan --config auto --sarif -o results.sarif .
```

## Useful Rulesets

| Ruleset | Description | Command |
|---------|-------------|---------|
| `auto` | Auto-detect language, general rules | `--config auto` |
| `p/security-audit` | Comprehensive security | `--config "p/security-audit"` |
| `p/secrets` | Hardcoded secrets | `--config "p/secrets"` |
| `p/owasp-top-ten` | OWASP Top 10 | `--config "p/owasp-top-ten"` |
| `p/ci` | CI-appropriate rules | `--config "p/ci"` |
| `p/python` | Python-specific | `--config "p/python"` |
| `p/javascript` | JS/TS-specific | `--config "p/javascript"` |

## Custom Rule Example
```yaml
rules:
  - id: hardcoded-password
    patterns:
      - pattern: password = "..."
      - pattern-not: password = ""
      - pattern-not: password = "changeme"
    message: "Hardcoded password detected"
    severity: ERROR
    languages: [python]

  - id: sql-injection
    patterns:
      - pattern: |
          cursor.execute(f"... {$VAR} ...")
      - pattern: |
          cursor.execute("..." + $VAR + "...")
    message: "Potential SQL injection - use parameterized queries"
    severity: ERROR
    languages: [python]
    
  - id: dangerous-eval
    pattern: eval($X)
    message: "eval() is dangerous with user input"
    severity: WARNING
    languages: [python, javascript]
```

## Filtering Results
```bash
# By severity
semgrep scan --config auto --severity ERROR .

# Exclude paths
semgrep scan --config auto --exclude "tests/*" --exclude "vendor/*" .

# Exclude rules
semgrep scan --config auto --exclude-rule "generic.secrets.*" .
```

## CI Integration
```yaml
# GitHub Actions
- name: Semgrep
  uses: returntocorp/semgrep-action@v1
  with:
    config: >-
      p/security-audit
      p/secrets

# GitLab CI
semgrep:
  image: returntocorp/semgrep
  script:
    - semgrep scan --config auto --sarif -o semgrep.sarif .
  artifacts:
    reports:
      sast: semgrep.sarif
```

## Severity Levels
- **ERROR**: High confidence, likely vulnerability
- **WARNING**: Medium confidence, investigate
- **INFO**: Low confidence, code smell
