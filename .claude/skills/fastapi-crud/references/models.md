# SQLAlchemy Models Reference

## Base Model Pattern
```python
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.database import Base

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow
    )

class Item(TimestampMixin, Base):
    __tablename__ = "items"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str | None] = mapped_column(String(1000))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    
    # Relationships
    user: Mapped["User"] = relationship(back_populates="items")
```

## Async Session Pattern
```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

engine = create_async_engine(
    "postgresql+asyncpg://user:pass@localhost/db",
    echo=True,  # SQL logging
    pool_size=5,
    max_overflow=10
)

async_session = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

async def get_db():
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
```

## Common Queries
```python
# Get by ID
item = await db.get(Item, id)

# Filter with where
from sqlalchemy import select
stmt = select(Item).where(Item.user_id == user_id)
result = await db.execute(stmt)
items = result.scalars().all()

# Pagination
stmt = select(Item).offset(skip).limit(limit)

# With relationships (eager loading)
from sqlalchemy.orm import selectinload
stmt = select(Item).options(selectinload(Item.user))
```
