# Alembic Migration Patterns

## Setup with Async

```python
# alembic/env.py
from sqlalchemy.ext.asyncio import create_async_engine
from app.models import Base

target_metadata = Base.metadata

async def run_async_migrations():
    engine = create_async_engine(config.get_main_option("sqlalchemy.url"))
    async with engine.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await engine.dispose()

def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()
```

## Common Migration Operations

```python
# Add column
op.add_column("users", sa.Column("bio", sa.Text(), nullable=True))

# Add index
op.create_index("ix_users_email", "users", ["email"], unique=True)

# Add foreign key
op.add_column("posts", sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id")))

# Rename column
op.alter_column("users", "name", new_column_name="full_name")

# Data migration
from alembic import op
from sqlalchemy import text
op.execute(text("UPDATE users SET role = 'user' WHERE role IS NULL"))
```

## Multi-Head Resolution

```bash
# Check for multiple heads
alembic heads

# Merge heads
alembic merge -m "merge heads" head1 head2

# Show migration history
alembic history --verbose
```

## Safety Checklist

- [ ] Migration is reversible (has downgrade)
- [ ] No data loss in downgrade
- [ ] Large table migrations use batches
- [ ] Index creation uses `CREATE INDEX CONCURRENTLY` for zero-downtime
- [ ] Tested against production-like data volume
