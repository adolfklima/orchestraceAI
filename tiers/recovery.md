# Recovery Protocol - Tier 1

## Error Categories

### 1. Tool Failures

| Error | Recovery |
|-------|----------|
| Semgrep not installed | `pip install semgrep` or skip to CodeQL |
| CodeQL not found | Download from GitHub releases, or use Semgrep only |
| AFL++ missing | `apt install afl++` or use address sanitizer |
| Python import error | Check PYTHONPATH, install requirements.txt |

### 2. Analysis Failures

| Error | Recovery |
|-------|----------|
| No findings | Expand rule sets, check excluded paths |
| Too many findings | Filter by severity, focus on CRITICAL/HIGH |
| False positives | Add to .semgrepignore, validate manually |
| Timeout | Reduce scope, split into smaller chunks |

### 3. Exploit Generation Failures

| Error | Recovery |
|-------|----------|
| Non-compilable exploit | Switch to frontier model (Claude Opus) |
| Missing dependencies | Install target-specific libraries |
| Environment mismatch | Use Docker to match target |
| Mitigation active | Document in report, try bypass |

## Stage-Specific Recovery

### Scanning Stage
```
Error: "Rule X failed to parse"
→ Skip rule, log warning, continue with remaining rules
→ Report partial results with caveat
```

### Validation Stage
```
Error: "Cannot reach vulnerable endpoint"
→ Check if endpoint exists
→ Verify authentication requirements
→ Try alternative entry points
→ Document as "potentially vulnerable, needs manual verification"
```

### Exploitation Stage
```
Error: "Exploit failed"
→ Check target version
→ Verify prerequisites (authentication, network access)
→ Try simpler payload
→ If still fails: mark as "theoretically exploitable" with conditions
```

### Patch Generation Stage
```
Error: "Patch breaks functionality"
→ Revert patch
→ Generate minimal fix instead of refactor
→ Add tests to verify fix doesn't break
→ Offer multiple patch options (security vs compatibility)
```

## Retry Logic

```python
MAX_RETRIES = 3
BACKOFF_SECONDS = [2, 5, 10]

for attempt in range(MAX_RETRIES):
    try:
        result = execute_tool(command)
        break
    except ToolError as e:
        if attempt < MAX_RETRIES - 1:
            wait(BACKOFF_SECONDS[attempt])
            log(f"Retry {attempt + 1}: {e}")
        else:
            fallback_to_alternative()
```

## Graceful Degradation

When full analysis isn't possible:

1. **Best effort scan**: Run what works, skip what doesn't
2. **Manual verification list**: Output checklist for human review
3. **Partial report**: Document what was tested and what wasn't
4. **Next steps**: Clear instructions to complete analysis

## Communication

When errors occur, tell the user:

1. What failed
2. Why it failed (if known)
3. What recovery was attempted
4. What the impact is
5. What they can do to help

Example:
```
⚠️ CodeQL analysis failed: database build error

Attempted recovery:
- Retried 3 times with backoff
- Tried alternative build commands
- Checked for missing dependencies

Impact: Deep dataflow analysis unavailable
Fallback: Using Semgrep-only scan (less precise)

To fix: Install build dependencies with `apt install build-essential`
Then retry with /scan --force-codeql
```

## Never
- Silently skip failures
- Report incomplete results as complete
- Give up without trying alternatives
- Leave user without next steps
