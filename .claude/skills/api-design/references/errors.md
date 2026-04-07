# Error Handling Reference

## RFC 9457 Problem Details Format

All error responses use `Content-Type: application/problem+json`.

```python
# app/errors/problem.py
from pydantic import BaseModel
from fastapi.responses import JSONResponse

PROBLEM_CONTENT_TYPE = "application/problem+json"

class ProblemDetail(BaseModel):
    """RFC 9457 Problem Details for HTTP APIs."""
    type: str = "about:blank"       # URI identifying the problem type
    title: str                       # Short, human-readable summary
    status: int                      # HTTP status code
    detail: str                      # Human-readable explanation for this occurrence
    instance: str | None = None      # URI of the specific occurrence
    # Extension members (any additional fields are allowed)

def problem_response(
    status: int,
    type_uri: str,
    title: str,
    detail: str,
    instance: str | None = None,
    **extensions,
) -> JSONResponse:
    body = ProblemDetail(
        type=type_uri,
        title=title,
        status=status,
        detail=detail,
        instance=instance,
    ).model_dump(exclude_none=True)
    body.update(extensions)
    return JSONResponse(status_code=status, media_type=PROBLEM_CONTENT_TYPE, content=body)
```

## Error Code Registry Pattern

Centralise all error types to keep `type` URIs consistent:

```python
# app/errors/registry.py
BASE = "https://api.example.com/problems"

class ErrorType:
    NOT_FOUND         = f"{BASE}/not-found"
    VALIDATION        = f"{BASE}/validation-error"
    UNAUTHORIZED      = f"{BASE}/unauthorized"
    FORBIDDEN         = f"{BASE}/forbidden"
    CONFLICT          = f"{BASE}/conflict"
    RATE_LIMITED      = f"{BASE}/rate-limited"
    INTERNAL          = f"{BASE}/internal-error"

# app/errors/handlers.py
from fastapi import Request
from app.errors.problem import problem_response
from app.errors.registry import ErrorType
from app.exceptions import NotFoundError, ConflictError

def register_exception_handlers(app) -> None:
    @app.exception_handler(NotFoundError)
    async def not_found(request: Request, exc: NotFoundError) -> JSONResponse:
        return problem_response(
            status=404,
            type_uri=ErrorType.NOT_FOUND,
            title="Resource Not Found",
            detail=str(exc),
            instance=str(request.url),
        )

    @app.exception_handler(ConflictError)
    async def conflict(request: Request, exc: ConflictError) -> JSONResponse:
        return problem_response(
            status=409,
            type_uri=ErrorType.CONFLICT,
            title="Conflict",
            detail=str(exc),
            instance=str(request.url),
        )
```

## Validation Error Responses (422)

FastAPI's default 422 format differs from RFC 9457. Override it:

```python
# app/errors/handlers.py
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    # Flatten Pydantic v2 errors into a readable list
    errors = [
        {
            "field": ".".join(str(loc) for loc in err["loc"] if loc != "body"),
            "message": err["msg"],
            "type": err["type"],
        }
        for err in exc.errors()
    ]
    return problem_response(
        status=422,
        type_uri=ErrorType.VALIDATION,
        title="Validation Error",
        detail="One or more fields failed validation.",
        instance=str(request.url),
        errors=errors,  # extension member
    )
```

Example response body:

```json
{
  "type": "https://api.example.com/problems/validation-error",
  "title": "Validation Error",
  "status": 422,
  "detail": "One or more fields failed validation.",
  "instance": "/v1/items",
  "errors": [
    {"field": "price", "message": "Input should be greater than 0", "type": "greater_than"}
  ]
}
```

## Rate Limit Responses (429 with Retry-After)

```python
# app/middleware/rate_limit.py
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from app.errors.problem import problem_response
from app.errors.registry import ErrorType

class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        allowed, retry_after = await check_rate_limit(request)
        if not allowed:
            resp = problem_response(
                status=429,
                type_uri=ErrorType.RATE_LIMITED,
                title="Too Many Requests",
                detail=f"Rate limit exceeded. Retry after {retry_after} seconds.",
                instance=str(request.url),
            )
            resp.headers["Retry-After"] = str(retry_after)
            resp.headers["X-RateLimit-Limit"] = "100"
            resp.headers["X-RateLimit-Remaining"] = "0"
            resp.headers["X-RateLimit-Reset"] = str(int(time.time()) + retry_after)
            return resp
        return await call_next(request)
```

Always include `Retry-After` on 429 so clients know when to retry rather than
hammering the server in a tight loop.
