---
name: fastapi-crud
description: >
  Creates FastAPI CRUD endpoints with async SQLAlchemy, Pydantic schemas,
  and proper error handling. Use when building REST APIs, database models,
  or backend services. Triggers: endpoint, API, CRUD, model, schema.
---

# FastAPI CRUD Skill

## Quick Pattern
```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/items", tags=["items"])

@router.get("/{id}", response_model=ItemResponse)
async def get_item(id: int, db: AsyncSession = Depends(get_db)):
    item = await db.get(Item, id)
    if not item:
        raise HTTPException(404, "Item not found")
    return item
```

## File Structure
```
app/
├── models/item.py      # SQLAlchemy model
├── schemas/item.py     # Pydantic schemas
├── routers/item.py     # FastAPI router
└── services/item.py    # Business logic
```

## Gotchas (Claude failure points)
1. **Async session**: Always use `AsyncSession`, never sync `Session`
2. **Pydantic v2**: Use `model_config = ConfigDict(from_attributes=True)`
3. **404 pattern**: Check `if not item` before returning, not after
4. **Dependency injection**: Use `Depends(get_db)`, not global session

## Database Guidelines
- Always create migration files for schema changes
- Use pgvector for embeddings (1536 dimensions for OpenAI)
- Test with fixtures, never against production data

## Related Skills
- Database patterns (migrations, pgvector, queries): `../database/SKILL.md`
- Testing patterns (pytest, fixtures, mocking): `../testing/SKILL.md`
- Docker setup (Dockerfile, compose): `../docker/SKILL.md`

## For Details
- Full model patterns: `references/models.md`
- Schema validation: `references/schemas.md`
- Error handling: `references/errors.md`
- Run validator: `!python scripts/validate_endpoint.py`
