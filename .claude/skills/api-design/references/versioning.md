# API Versioning Reference

## Strategy Comparison

| Strategy | Example | Pros | Cons |
|----------|---------|------|------|
| URL prefix | `/v1/users` | Explicit, cacheable, easy routing | URL changes, not "pure REST" |
| Header | `Accept: application/vnd.api.v1+json` | Clean URLs, REST-correct | Hard to test in browser, proxy caching issues |
| Query param | `/users?version=1` | No URL change | Pollutes query space, easy to omit |

**Recommendation:** URL prefix for public APIs (explicit, debuggable); header versioning for internal APIs where URL cleanliness matters.

## URL Versioning (`/v1/users`)

```python
# app/main.py
from fastapi import FastAPI
from app.routers.v1 import router as v1_router
from app.routers.v2 import router as v2_router

app = FastAPI()
app.include_router(v1_router, prefix="/v1")
app.include_router(v2_router, prefix="/v2")

# app/routers/v1/__init__.py
from fastapi import APIRouter
from app.routers.v1 import items, users

router = APIRouter()
router.include_router(items.router, prefix="/items", tags=["v1/items"])
router.include_router(users.router, prefix="/users", tags=["v1/users"])
```

Keep v1 and v2 as separate router modules. Avoid trying to share too much
logic between versions — the maintenance cost of abstraction usually exceeds
the duplication cost.

## Header Versioning (`Accept: application/vnd.api.v1+json`)

```python
# app/middleware/versioning.py
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import re

VERSION_PATTERN = re.compile(r"application/vnd\.api\.v(\d+)\+json")

class AcceptVersionMiddleware(BaseHTTPMiddleware):
    """Extract API version from Accept header and expose as request.state.version."""

    async def dispatch(self, request: Request, call_next) -> Response:
        accept = request.headers.get("Accept", "")
        match = VERSION_PATTERN.search(accept)
        request.state.version = int(match.group(1)) if match else 1
        response = await call_next(request)
        response.headers["Content-Type"] = f"application/vnd.api.v{request.state.version}+json"
        return response

# Usage in a route
@router.get("/users/{user_id}")
async def get_user(user_id: int, request: Request) -> dict:
    if request.state.version >= 2:
        return await user_service.get_v2(user_id)
    return await user_service.get_v1(user_id)
```

## Query Parameter Versioning (`?version=1`)

```python
from fastapi import Query

@router.get("/users/{user_id}")
async def get_user(
    user_id: int,
    version: int = Query(default=1, ge=1, le=2),
) -> dict:
    if version == 2:
        return await user_service.get_v2(user_id)
    return await user_service.get_v1(user_id)
```

## Deprecation Headers and Sunset Policy

Signal deprecation before removal so clients can migrate gracefully.

```python
# app/middleware/deprecation.py
from datetime import date
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

DEPRECATED_PREFIXES: dict[str, date] = {
    "/v1/": date(2026, 6, 30),  # sunset date
}

class DeprecationMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        for prefix, sunset in DEPRECATED_PREFIXES.items():
            if request.url.path.startswith(prefix):
                response.headers["Deprecation"] = "true"
                response.headers["Sunset"] = sunset.strftime("%a, %d %b %Y 00:00:00 GMT")
                response.headers["Link"] = (
                    '</v2/docs>; rel="successor-version", '
                    '<https://docs.example.com/migration/v1-to-v2>; rel="deprecation"'
                )
                break
        return response
```

Response headers clients will receive on deprecated endpoints:

```http
Deprecation: true
Sunset: Tue, 30 Jun 2026 00:00:00 GMT
Link: </v2/docs>; rel="successor-version", <https://docs.example.com/migration/v1-to-v2>; rel="deprecation"
```

## Versioning Checklist

- [ ] New breaking change? Bump major version (`v1` -> `v2`).
- [ ] Non-breaking addition (new optional field, new endpoint)? No version bump needed.
- [ ] Announce sunset date at least 6 months before removal.
- [ ] Add deprecation headers the day the new version ships.
- [ ] Keep deprecated version running until sunset date.
- [ ] Send sunset reminders to registered API consumers at 90, 30, and 7 days.
