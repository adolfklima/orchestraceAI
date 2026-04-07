# Agent Orchestration Guide

## Agent Roster

| Agent | Model | Role | Tools |
|-------|-------|------|-------|
| `pm-spec` | opus | Requirements → specs | Read, Glob, Grep, Write |
| `architect` | opus | System design → ADRs | Read, Glob, Grep, Write |
| `coder` | sonnet | Implementation | Read, Write, Edit, Bash, Glob, Grep |
| `reviewer` | opus | Code review | Read, Glob, Grep |
| `tester` | sonnet | Test automation | Read, Write, Bash, Grep |
| `designer` | sonnet | UI/UX design | Read, Write, Glob, Grep |
| `devops` | sonnet | Infrastructure | Read, Write, Bash, Glob, Grep |
| `researcher` | opus | Technical research | Read, Glob, Grep, WebSearch, WebFetch |
| `offsec-specialist` | opus | Security testing | All (requires SECURITY_MODE) |
| `gui-automation-specialist` | opus | Desktop automation | All + Agent S |

## Three-Stage Pipeline

```
User request
    ↓
@pm-spec → writes spec in docs/specs/
    ↓
@architect → creates ADR, defines tasks
    ↓
@coder → implements with tests
    ↓
@reviewer → validates (parallel: security + quality + performance)
    ↓
@tester → runs full test suite
```

## Coordination Patterns

### Worktree Isolation
Each agent works in its own git worktree to avoid conflicts:
```
claude --worktree "implement feature X"
```

### Handoff Protocol
Use `/handoff` before ending a session to save context in HANDOFF.md.

### Parallel Review
Spawn multiple reviewers for thorough analysis:
```
@reviewer "Security focus on auth module"
@reviewer "Performance focus on database queries"
@reviewer "Code quality focus on API layer"
```

## Principle of Least Privilege
- `architect` and `reviewer` have NO Bash access — read-only analysis
- `coder` has full file access but limited to src/app/tests directories via settings.json
- `offsec-specialist` requires explicit SECURITY_MODE=1
