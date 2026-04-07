# Async SQLAlchemy Query Patterns

## CRUD Operations

```python
# Create
async def create_item(db: AsyncSession, data: ItemCreate) -> Item:
    item = Item(**data.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item

# Read with eager loading
async def get_user_with_posts(db: AsyncSession, user_id: int) -> User:
    stmt = (
        select(User)
        .options(selectinload(User.posts))
        .where(User.id == user_id)
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

# Update
async def update_item(db: AsyncSession, item_id: int, data: ItemUpdate) -> Item:
    stmt = select(Item).where(Item.id == item_id)
    result = await db.execute(stmt)
    item = result.scalar_one_or_none()
    if not item:
        return None  # Caller handles not-found (e.g. HTTPException in router)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    await db.commit()
    await db.refresh(item)
    return item

# Delete
async def delete_item(db: AsyncSession, item_id: int) -> None:
    stmt = select(Item).where(Item.id == item_id)
    result = await db.execute(stmt)
    item = result.scalar_one_or_none()
    if not item:
        return None  # Caller handles not-found (e.g. HTTPException in router)
    await db.delete(item)
    await db.commit()
```

## Pagination

```python
async def list_items(db: AsyncSession, skip: int = 0, limit: int = 20) -> list[Item]:
    stmt = select(Item).offset(skip).limit(limit).order_by(Item.created_at.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())
```

## Bulk Operations

```python
# Bulk insert
async def bulk_create(db: AsyncSession, items: list[ItemCreate]) -> None:
    db.add_all([Item(**i.model_dump()) for i in items])
    await db.commit()

# Bulk update
from sqlalchemy import update
stmt = update(Item).where(Item.status == "draft").values(status="published")
await db.execute(stmt)
await db.commit()
```

## Transaction Management

```python
async def transfer_funds(db: AsyncSession, from_id: int, to_id: int, amount: float):
    async with db.begin():
        from_acc = await db.get(Account, from_id, with_for_update=True)
        to_acc = await db.get(Account, to_id, with_for_update=True)
        from_acc.balance -= amount
        to_acc.balance += amount
```
