# Contributing to orchestrace-AI

## Adding a New Skill

1. Create directory: `.claude/skills/<name>/`
2. Create `SKILL.md` with frontmatter:
   ```yaml
   ---
   name: <name>
   description: >
     One-line description.
     Use for: ...
     Triggers: keyword1, keyword2, ...
   ---
   ```
3. Add `references/` for detailed docs (loaded on demand)
4. Add `scripts/` for validation scripts (optional)
5. Keep SKILL.md under ~800 tokens — move details to references/
6. Add cross-references via `## Related Skills`
7. Add gotchas to `docs/GOTCHAS.md`

## Adding a New Agent

1. Create `.claude/agents/<name>.md` with frontmatter:
   ```yaml
   ---
   name: <name>
   description: >
     What this agent does.
   model: opus | sonnet
   tools: ["Read", "Glob", ...]
   ---
   ```
2. Follow principle of least privilege for tools
3. Update `.claude/agents/README.md` roster table
4. Define clear output format

## Adding a New Hook

1. Create script in `.claude/hooks/scripts/`
2. Source `lib/common.sh` for shared utilities
3. Register in `.claude/hooks/hooks.json`
4. Use `>&2` for user-facing messages, stdout for JSON
5. Exit codes: 0 = allow, 2 = block

## Adding a New Command

1. Create `.claude/commands/<name>.md`
2. Define workflow steps, output format
3. Reference skills for domain knowledge (don't duplicate)

## Code Standards
- Shell scripts: `set -euo pipefail`, `#!/usr/bin/env bash`
- Python: type hints, docstrings, black + isort
- All comments in English
- Conventional commits: `feat:`, `fix:`, `docs:`
