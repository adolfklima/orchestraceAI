# Claude Code GitHub Action Setup

## Installation

```bash
# In Claude Code terminal
/install-github-app
```

## Repository Setup

1. Add `ANTHROPIC_API_KEY` to repository secrets
2. Copy workflow from `examples/claude.yml`
3. Enable GitHub App permissions

## Workflow Configuration

```yaml
name: Claude Code
on:
  pull_request:
    types: [opened, synchronize]
  issue_comment:
    types: [created]

jobs:
  claude:
    if: |
      github.event_name == 'pull_request' ||
      (github.event_name == 'issue_comment' && contains(github.event.comment.body, '@claude'))
    runs-on: ubuntu-latest
    steps:
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          model: claude-sonnet-4-20250514
```

## CLAUDE.md in CI

Claude Code respects `CLAUDE.md` in CI pipelines. Add CI-specific instructions:

```markdown
## CI Guidelines
- Run `pytest --tb=short` for concise output
- Use conventional commit messages
- Always check coverage threshold
```

## Trigger via PR Comment

```
@claude review this PR for security issues
@claude suggest improvements to the test coverage
@claude fix the failing tests
```
