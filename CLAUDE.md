# Universal Claude Code Workspace

## Quick Start
```bash
npm run build && npm test
# or: pip install -e . && pytest
```

## Stack
Python 3.11+ | FastAPI | PostgreSQL | pgvector | Docker | React/Vue | Tailwind

## Code Standards
- Typing hints required, docstrings for public functions
- Tests: pytest with fixtures, 80% coverage target
- Format: black + isort (Python), prettier (JS/TS)
- Commits: conventional commits (feat:, fix:, docs:)

## Verification
After implementing changes, always verify:
1. Run tests (`pytest` or `npm test`) and confirm they pass
2. Run linter (`black --check` / `prettier --check`) on changed files
3. Check for no TODO/FIXME left in changed files
4. Ensure no secrets or .env files are committed

## Agent Workflow
1. `/plan` → architect agent → creates spec
2. Code → coder agent → implements
3. `/review` → reviewer agent → validates
4. `/deploy` → devops agent → ships

## Context Management
- Use /compact at 50% context usage
- Use /clear when switching tasks
- Skills load on-demand, don't duplicate in prompts

## For Details
See `.claude/skills/` for domain knowledge (progressive disclosure).
See `docs/GOTCHAS.md` for known failure points.
