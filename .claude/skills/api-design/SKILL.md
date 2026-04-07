---
name: api-design
description: >
  REST API design patterns including resource naming, error formats, versioning, and pagination.
  Use for: endpoint design, error responses, API versioning, pagination, REST conventions.
  Triggers: API design, REST, endpoint, versioning, pagination, error format, RFC 9457, Problem Details.
---

# API Design Skill

## Quick Pattern: RESTful Resource Endpoint

```python
from fastapi import APIRouter, status

router = APIRouter(prefix="/v1/articles", tags=["articles"])

@router.get("", response_model=PagedResponse[ArticleResponse])
async def list_articles(
    params: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
) -> PagedResponse[ArticleResponse]:
    return await article_service.list(db, params)

@router.post("", response_model=ArticleResponse, status_code=status.HTTP_201_CREATED)
async def create_article(
    body: ArticleCreate,
    db: AsyncSession = Depends(get_db),
) -> ArticleResponse:
    return await article_service.create(db, body)

@router.delete("/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_article(
    article_id: int,
    db: AsyncSession = Depends(get_db),
) -> None:
    await article_service.delete(db, article_id)
```

## Quick Pattern: RFC 9457 Problem Details

```python
class ProblemDetail(BaseModel):
    type: str = "about:blank"
    title: str
    status: int
    detail: str
    instance: str | None = None
```

Exception handler registration and validation error formatting — see `references/errors.md`.

## Gotchas

1. **Plural nouns** — Resources are always plural (`/articles`, `/users`), never verbs (`/getArticle`, `/createUser`).
2. **HTTP methods** — `GET` is safe and idempotent; `PUT` replaces the entire resource; `PATCH` partially updates; never use `GET` for state mutations.
3. **Idempotency** — `PUT` and `DELETE` must be idempotent; `POST` is not; provide an `Idempotency-Key` header for non-idempotent operations clients may retry.
4. **HATEOAS** — Only add `_links` if clients actually navigate them; unused HATEOAS bloats responses and adds maintenance burden.
5. **Content negotiation** — Set `media_type="application/problem+json"` on error responses; clients that check `Content-Type` will break if you return `application/json` for errors.

## Related Skills
- FastAPI CRUD implementation: `../fastapi-crud/SKILL.md`
- Authentication & authorization: `../auth/SKILL.md`

## For Details

- Offset, cursor & keyset pagination: `references/pagination.md`
- RFC 9457 errors, validation & rate limit responses: `references/errors.md`
- URL, header & query param versioning: `references/versioning.md`
