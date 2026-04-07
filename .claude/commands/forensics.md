# /forensics - OSS GitHub Forensic Investigation

Evidence-backed investigation of GitHub repositories for security incidents.

## Usage
```
/forensics <repo_url> [--focus <area>] [--since <date>]
```

## Focus Areas
- `commits` - Suspicious commit patterns
- `contributors` - Contributor analysis
- `dependencies` - Supply chain risks
- `secrets` - Leaked credentials
- `backdoors` - Malicious code patterns

## Workflow

### Phase 1: Repository Reconnaissance
```bash
# Clone with full history
git clone --mirror <repo_url> repo.git
cd repo.git

# Basic stats
git shortlog -sn --all
git log --oneline --all | wc -l
```

### Phase 2: Timeline Analysis
```bash
# Commits by date (look for anomalies)
git log --format="%ai %an" --all | sort | uniq -c

# Weekend/night commits (unusual for corporate)
git log --format="%ad %an %s" --date=format:"%u %H" --all

# Force pushes (history rewriting)
git reflog --all | grep -i "forced"
```

### Phase 3: Contributor Investigation
```bash
# Email domains
git log --format="%ae" --all | sort | uniq -c | sort -rn

# Single-commit contributors (red flag for backdoors)
git shortlog -sn --all | awk '$1 == 1'

# Contributors who left after specific commits
```

### Phase 4: Code Analysis
```bash
# Suspicious patterns
grep -rn "eval(" --include="*.py" --include="*.js"
grep -rn "exec(" --include="*.py"
grep -rn "curl.*|.*sh" --include="*.sh"
grep -rn "base64" --include="*"

# Obfuscated code
grep -rn "\\x[0-9a-f]" --include="*.py" --include="*.js"

# Network calls in unexpected places
grep -rn "requests\|urllib\|fetch\|axios" --include="*"
```

### Phase 5: Dependency Forensics
```bash
# Check for typosquatting
# Compare package names against known-good lists

# Pinned vs unpinned versions
grep -E "==[0-9]" requirements.txt
grep -E '": "\^' package.json

# Deleted/yanked packages
# Cross-reference with PyPI/npm security advisories
```

### Phase 6: Secret Detection
```bash
# Use gitleaks
gitleaks detect --source . --verbose

# Historical secrets (even if removed)
git log -p --all -S "API_KEY\|SECRET\|PASSWORD\|TOKEN"

# .env files in history
git log --all --full-history -- "*.env*"
```

### Phase 7: Backdoor Patterns
Look for:
- Conditional execution based on date/time
- Environment variable triggers
- Hardcoded IPs/domains
- Steganography in assets
- Minified code with suspicious diffs
- CI/CD workflow modifications

## Output Format
```
## Forensic Report: <repo>

**Investigation Date:** YYYY-MM-DD
**Repository:** <url>
**Commits Analyzed:** X
**Contributors:** X
**Date Range:** X to Y

### Executive Summary
[2-3 sentence summary of findings]

### Timeline of Suspicious Events
| Date | Actor | Event | Severity |
|------|-------|-------|----------|
| ... | ... | ... | ... |

### Findings

#### [F-001] <Finding Title>
**Severity:** HIGH/MEDIUM/LOW
**Evidence:**
- <specific commit/file/line>
**Analysis:**
<explanation>

### Indicators of Compromise (IOCs)
- Hashes: ...
- IPs/Domains: ...
- File paths: ...

### Recommendations
1. ...
```

## Tools Required
- git
- gitleaks (`brew install gitleaks`)
- trufflehog (optional)
- grep, awk, sed

## References
- RAPTOR OSS Forensics module
- GitHub Security Advisories API
- OSV (Open Source Vulnerabilities) database
