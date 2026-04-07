#!/usr/bin/env python3
"""Validates Alembic migration files for common issues."""
import sys
import re
from pathlib import Path

def validate_migration(filepath: str) -> list[str]:
    """Check migration file for common problems."""
    issues = []
    content = Path(filepath).read_text()

    # Must have downgrade function
    if "def downgrade" not in content:
        issues.append("Missing downgrade() function")

    # Check for empty downgrade
    if re.search(r"def downgrade\(\)[^:]*:\s*\n\s*pass", content):
        issues.append("Empty downgrade() - migration is not reversible")

    # Check for raw SQL without text()
    if re.search(r'op\.execute\(["\']', content):
        issues.append("Use text() wrapper for raw SQL: op.execute(text('...'))")

    # Check for DROP without backup
    if "drop_table" in content or "drop_column" in content:
        issues.append("WARNING: Destructive operation (DROP) - ensure data backup exists")

    # Check for large table operations without batching
    if "add_column" in content and "batch_alter_table" not in content:
        if "nullable=False" in content and "server_default" not in content:
            issues.append("Adding NOT NULL column without server_default will fail on existing rows")

    return issues

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: validate_migration.py <migration_file>")
        sys.exit(1)

    issues = validate_migration(sys.argv[1])
    if issues:
        print("Migration issues found:")
        for issue in issues:
            print(f"  - {issue}")
        sys.exit(1)
    else:
        print("Migration OK")
