---
name: database
description: >
  PostgreSQL + pgvector + async SQLAlchemy + Alembic patterns.
  Use for: database models, migrations, vector search, connection pooling.
  Triggers: database, migration, PostgreSQL, pgvector, Alembic, SQLAlchemy, schema.
---

# Database Skill

## Quick Pattern: Async Model + Session

```python
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, DateTime, func
from datetime import datetime

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

# Engine + session factory
# NEVER hardcode credentials — use environment variables
import os
engine = create_async_engine(os.environ["DATABASE_URL"], pool_size=20, pool_pre_ping=True)
async_session = async_sessionmaker(engine, expire_on_commit=False)

async def get_db():
    async with async_session() as session:
        yield session
```

## Quick Pattern: Alembic Migration

```bash
# Init
alembic init alembic

# Generate migration from model changes
alembic revision --autogenerate -m "add users table"

# Apply
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Quick Pattern: pgvector

```python
from pgvector.sqlalchemy import Vector

class Document(Base):
    __tablename__ = "documents"
    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column()
    embedding = mapped_column(Vector(1536))  # OpenAI text-embedding-3-small
```

## Gotchas

1. **Async session lifecycle** — Always use `async with` context manager, never hold sessions across requests
2. **N+1 queries** — Use `selectinload()` or `joinedload()` for relationships, never lazy loading in async
3. **Migration ordering** — Always check `alembic heads` for multiple heads, merge with `alembic merge`
4. **pgvector dimensions** — OpenAI=1536, Cohere=1024, must match model output exactly
5. **expire_on_commit** — Set to `False` in async to avoid lazy-load exceptions after commit
6. **pool_pre_ping** — Always enable to verify connections before use

## Related Skills
- FastAPI CRUD patterns: `../fastapi-crud/SKILL.md`
- Testing with DB fixtures: `../testing/SKILL.md`

## For Details

- Migration patterns: `references/migrations.md`
- pgvector search: `references/pgvector.md`
- Query patterns: `references/queries.md`
- Validation: `scripts/validate_migration.py`
