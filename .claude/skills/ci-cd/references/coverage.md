# Coverage Reporting Patterns

## pytest Coverage Config

```toml
# pyproject.toml
[tool.coverage.run]
source = ["app", "src"]
omit = ["*/tests/*", "*/migrations/*"]

[tool.coverage.report]
fail_under = 80
show_missing = true
exclude_lines = [
    "pragma: no cover",
    "if TYPE_CHECKING:",
    "if __name__ == .__main__.",
]
```

## Coverage Comment on PR

```yaml
- name: Coverage Report
  uses: orgoro/coverage@v3.2
  with:
    coverageFile: coverage.xml
    token: ${{ secrets.GITHUB_TOKEN }}
    thresholdAll: 0.80
```

## Codecov Integration

```yaml
- name: Upload to Codecov
  uses: codecov/codecov-action@v4
  with:
    file: coverage.xml
    token: ${{ secrets.CODECOV_TOKEN }}
    fail_ci_if_error: true
```

## Coverage Badge

```markdown
![Coverage](https://codecov.io/gh/owner/repo/branch/main/graph/badge.svg)
```
