# Analysis Guidance - Tier 1

## Adversarial Prioritization Formula

```
Priority = (Impact × Exploitability) / Detection Time
```

Where:
- **Impact**: 1-10 scale (data breach = 10, DoS = 5, info disclosure = 3)
- **Exploitability**: 1-10 scale (unauthenticated RCE = 10, complex chain = 3)
- **Detection Time**: Hours to detect if exploited (lower = more urgent)

## Exploitation Thinking Framework

### 1. Source-to-Sink Analysis
```
User Input (source) → Transformations → Dangerous Function (sink)
```

Questions to ask:
- Where does untrusted data enter?
- What sanitization exists between source and sink?
- Can sanitization be bypassed?

### 2. Attack Surface Mapping
1. Entry points (APIs, forms, file uploads, webhooks)
2. Authentication boundaries
3. Trust boundaries
4. Data flows across boundaries

### 3. Vulnerability Classes to Check

| Class | Indicators | Tools |
|-------|-----------|-------|
| Injection (SQLi, XSS, Command) | String concatenation, user input in queries | Semgrep, CodeQL |
| Authentication | Session handling, password storage, MFA bypass | Manual review |
| Authorization | IDOR, privilege escalation, missing checks | CodeQL dataflow |
| Cryptography | Weak algorithms, hardcoded keys, bad random | Semgrep rules |
| Deserialization | pickle, yaml.load, JSON.parse of user data | Pattern matching |

## Dataflow Validation

### Source Control Analysis
```python
# Dangerous: source reaches sink without sanitization
user_input → database_query()  # SQLi

# Safe: sanitized
user_input → parameterize() → database_query()  # OK
```

### Sanitizer Bypass Techniques
1. Encoding tricks (double URL encoding, Unicode normalization)
2. Parser differentials (WAF vs backend interpretation)
3. Type juggling (string to array, null bytes)
4. Truncation attacks

## Decision Templates

After every scan, present these options:

1. **Deep dive**: Analyze the most critical finding in detail
2. **Exploit PoC**: Generate proof-of-concept for top vulnerability
3. **Patch generation**: Create secure fix for findings
4. **Full report**: Generate comprehensive security report
5. **Expand scope**: Scan additional components/dependencies

## Output Format

```markdown
## Finding: [Vulnerability Type]

**Severity**: CRITICAL | HIGH | MEDIUM | LOW
**CVSS**: X.X
**Location**: file:line

**Description**: [What the vulnerability is]

**Attack Scenario**:
1. Attacker does X
2. This causes Y
3. Result: Z (impact)

**Proof of Concept**:
```code
[Exploit code if safe to show]
```

**Remediation**:
```code
[Fixed code]
```

**References**: [CVE, CWE, OWASP links]
```

## Never
- Skip validation of findings
- Assume sanitization works without checking
- Ignore "low severity" issues in chains
- Trust framework magic without verification
