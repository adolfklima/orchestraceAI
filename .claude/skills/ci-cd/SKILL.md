---
name: ci-cd
description: >
  GitHub Actions workflows for Python/FastAPI projects with Docker.
  Use for: CI pipelines, automated testing, deployment, coverage reporting.
  Triggers: CI, CD, GitHub Actions, workflow, pipeline, deploy, coverage.
---

# CI/CD Skill

## Quick Pattern: Python CI Workflow

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: pgvector/pgvector:pg16
        env:
          POSTGRES_DB: test
          POSTGRES_PASSWORD: test
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: "pip"

      - run: pip install -r requirements.txt

      - name: Lint
        run: |
          black --check .
          isort --check .

      - name: Test
        env:
          DATABASE_URL: postgresql+asyncpg://postgres:test@localhost:5432/test
        run: pytest --cov=app --cov-report=xml -q

      - name: Coverage
        uses: orgoro/coverage@v3.2
        with:
          coverageFile: coverage.xml
          token: ${{ secrets.GITHUB_TOKEN }}
```

## Gotchas

1. **Secret management** — Never hardcode secrets, use `${{ secrets.NAME }}`
2. **Caching** — Always cache pip/npm dependencies for speed
3. **Matrix testing** — Use `strategy.matrix` for multiple Python versions
4. **Artifact retention** — Set `retention-days` to avoid storage costs
5. **Branch protection** — Require CI to pass before merge

## Related Skills
- Docker build patterns: `../docker/SKILL.md`
- Testing patterns: `../testing/SKILL.md`

## For Details
- Docker build + push workflow: `references/workflows.md`
- Claude Code Action setup: `references/claude-action.md`

- Coverage patterns: `references/coverage.md`
