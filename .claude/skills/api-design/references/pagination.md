# Pagination Reference

## Offset Pagination (simple, avoid for large datasets)

```python
# schemas/pagination.py
from pydantic import BaseModel, Field
from typing import Generic, TypeVar

T = TypeVar("T")

class OffsetParams(BaseModel):
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)

class PagedResponse(BaseModel, Generic[T]):
    total: int
    offset: int
    limit: int
    items: list[T]

# services/item.py
async def list_items(
    db: AsyncSession,
    params: OffsetParams,
) -> PagedResponse[ItemResponse]:
    total = await db.scalar(select(func.count()).select_from(Item))
    rows = await db.scalars(
        select(Item).offset(params.offset).limit(params.limit).order_by(Item.id)
    )
    return PagedResponse(
        total=total,
        offset=params.offset,
        limit=params.limit,
        items=[ItemResponse.model_validate(r) for r in rows],
    )
```

Drawbacks: `OFFSET N` forces the DB to scan and discard N rows; slow and
produces duplicate/missing items if rows are inserted between pages.

## Cursor-Based Pagination (recommended)

Encode the last-seen position as an opaque cursor; the server decodes it:

```python
# schemas/cursor.py
import base64, json
from pydantic import BaseModel
from typing import Generic, TypeVar

T = TypeVar("T")

class CursorParams(BaseModel):
    cursor: str | None = None
    limit: int = Field(default=20, ge=1, le=100)

class CursorResponse(BaseModel, Generic[T]):
    items: list[T]
    next_cursor: str | None

def encode_cursor(position: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(position).encode()).decode()

def decode_cursor(cursor: str) -> dict:
    return json.loads(base64.urlsafe_b64decode(cursor.encode()))

# services/item.py
async def list_items_cursor(
    db: AsyncSession,
    params: CursorParams,
) -> CursorResponse[ItemResponse]:
    query = select(Item).order_by(Item.created_at.desc(), Item.id.desc())

    if params.cursor:
        pos = decode_cursor(params.cursor)
        query = query.where(
            or_(
                Item.created_at < pos["created_at"],
                and_(Item.created_at == pos["created_at"], Item.id < pos["id"]),
            )
        )

    rows = list(await db.scalars(query.limit(params.limit + 1)))
    has_more = len(rows) > params.limit
    rows = rows[: params.limit]

    next_cursor = None
    if has_more and rows:
        last = rows[-1]
        next_cursor = encode_cursor({
            "created_at": last.created_at.isoformat(),
            "id": last.id,
        })

    return CursorResponse(
        items=[ItemResponse.model_validate(r) for r in rows],
        next_cursor=next_cursor,
    )
```

## Keyset Pagination (best performance at scale)

Uses an indexed column directly in `WHERE` — O(log N) regardless of page depth:

```python
async def list_items_keyset(
    db: AsyncSession,
    after_id: int | None,
    limit: int = 20,
) -> list[ItemResponse]:
    """Return up to `limit` items with id > after_id, ordered by id ASC."""
    query = select(Item).order_by(Item.id.asc()).limit(limit)
    if after_id is not None:
        query = query.where(Item.id > after_id)
    rows = await db.scalars(query)
    return [ItemResponse.model_validate(r) for r in rows]
```

Requires a monotonically increasing indexed column (`id`, `ulid`, timestamp+id).
Does not support random-access (cannot jump to page 5 directly).

## Response Format Comparison

| Format | Total count | Random access | DB performance | Stable pages |
|--------|-------------|---------------|----------------|--------------|
| Offset | Yes | Yes | Poor (large N) | No |
| Cursor | No* | No | Good | Yes |
| Keyset | No* | No | Excellent | Yes |

*Add a separate `GET /items/count` endpoint when a total is required.

```json
// Cursor response envelope
{
  "items": [...],
  "next_cursor": "eyJjcmVhdGVkX2F0IjoiMjAyNS0wMS0wMVQwMDowMDowMFoiLCJpZCI6NDJ9",
  "limit": 20
}
```
