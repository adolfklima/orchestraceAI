---
name: review
description: >
  Comprehensive code review with multiple perspectives.
  Use before merging, after implementing a feature, or for security audits.
  Can spawn parallel reviewers for thorough analysis.
---

# Code Review Command

Perform thorough code review with optional multi-agent analysis.

## Quick Review (single pass)

```bash
# Get changed files
git diff --name-only HEAD~1
```

Then review each file for:
- Security issues
- Bugs and edge cases
- Performance concerns
- Code quality

## Deep Review (multi-agent)

For thorough review, spawn parallel reviewers:

```
# Security focus
Agent(
  subagent_type="reviewer",
  description="Security audit",
  prompt="Review these files for security vulnerabilities: $FILES. Focus on injection, auth, data exposure.",
  run_in_background: true
)

# Performance focus
Agent(
  subagent_type="reviewer", 
  description="Performance review",
  prompt="Review these files for performance issues: $FILES. Focus on N+1 queries, memory leaks, inefficient algorithms.",
  run_in_background: true
)

# Code quality focus
Agent(
  subagent_type="reviewer",
  description="Quality review", 
  prompt="Review these files for code quality: $FILES. Focus on readability, DRY, SOLID principles.",
  run_in_background: true
)
```

Wait for all reviewers, then synthesize findings.

## Review Output Format

```markdown
## Code Review: [PR/Feature Name]

**Verdict**: 🟢 Approve | 🟡 Approve with comments | 🔴 Request changes

### Critical Issues (must fix)
1. [file:line] **SECURITY**: Issue description
2. [file:line] **BUG**: Issue description

### Warnings (should fix)
1. [file:line] Issue description

### Suggestions (nice to have)
1. [file:line] Suggestion

### Positive Notes
- Good pattern usage in X
- Well-tested Y

### Summary
[2-3 sentence summary of overall code quality]
```

## Checklist

- [ ] No hardcoded secrets
- [ ] Error handling complete
- [ ] Tests cover new code
- [ ] No console.log/print left
- [ ] Types are correct
- [ ] Docs updated if needed
