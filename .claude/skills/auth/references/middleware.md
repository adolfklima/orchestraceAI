# Auth Middleware Patterns

## FastAPI Depends() Auth Dependency

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError, jwt

bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Resolve and validate the Bearer token, returning the active user.

    Raises:
        HTTPException 401: Missing, malformed, or expired token.
        HTTPException 401: User not found or deactivated.
    """
    if credentials is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token", {"WWW-Authenticate": "Bearer"})

    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            raise JWTError("Wrong token type")
        user_id: str = payload["sub"]
    except (JWTError, KeyError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token", {"WWW-Authenticate": "Bearer"})

    user = await db.get(User, int(user_id))
    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found or deactivated")

    return user


# Convenience alias for optional auth (returns None for unauthenticated requests)
async def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: AsyncSession = Depends(get_db),
) -> User | None:
    if credentials is None:
        return None
    try:
        return await get_current_user(credentials, db)
    except HTTPException:
        return None
```

## Role-Based Access Control (RBAC)

```python
from enum import StrEnum


class Role(StrEnum):
    VIEWER = "viewer"
    EDITOR = "editor"
    ADMIN = "admin"


# Role hierarchy: higher index = more permissions
ROLE_HIERARCHY: list[Role] = [Role.VIEWER, Role.EDITOR, Role.ADMIN]


def require_role(minimum_role: Role):
    """Factory that returns a FastAPI dependency enforcing a minimum role.

    Usage:
        @router.delete("/{id}", dependencies=[Depends(require_role(Role.ADMIN))])
        async def delete_item(...): ...
    """
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        user_level = ROLE_HIERARCHY.index(Role(current_user.role))
        required_level = ROLE_HIERARCHY.index(minimum_role)
        if user_level < required_level:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                f"Requires '{minimum_role}' role or higher",
            )
        return current_user

    return role_checker


# Usage examples
# @router.get("/admin/stats", dependencies=[Depends(require_role(Role.ADMIN))])
# @router.patch("/items/{id}", dependencies=[Depends(require_role(Role.EDITOR))])
```

## API Key Authentication

```python
from fastapi import Security
from fastapi.security import APIKeyHeader
import hashlib

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def get_api_key_user(
    api_key: str | None = Security(api_key_header),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Authenticate a request using a hashed API key stored in the database.

    Keys are stored as SHA-256 hashes — never store raw keys.
    """
    if not api_key:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing API key")

    key_hash = hashlib.sha256(api_key.encode()).hexdigest()

    from sqlalchemy import select
    stmt = select(ApiKey).where(ApiKey.key_hash == key_hash, ApiKey.is_active == True)
    result = await db.execute(stmt)
    api_key_record = result.scalar_one_or_none()

    if not api_key_record:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid API key")

    # Update last-used timestamp without blocking
    api_key_record.last_used_at = datetime.now(timezone.utc)
    await db.commit()

    return await db.get(User, api_key_record.user_id)
```

## Rate Limiting Per User

```python
from redis.asyncio import Redis
import time


async def rate_limit(
    requests_per_minute: int = 60,
    current_user: User = Depends(get_current_user),
    redis: Redis = Depends(get_redis),
) -> None:
    """Sliding window rate limiter using Redis sorted sets.

    Raises:
        HTTPException 429: When the user exceeds the per-minute request quota.
    """
    key = f"rate_limit:{current_user.id}"
    now = time.time()
    window_start = now - 60

    pipe = redis.pipeline()
    pipe.zremrangebyscore(key, 0, window_start)       # Remove old entries
    pipe.zadd(key, {str(now): now})                   # Add current request
    pipe.zcard(key)                                   # Count requests in window
    pipe.expire(key, 61)                              # Auto-clean the key
    results = await pipe.execute()

    request_count: int = results[2]
    if request_count > requests_per_minute:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            "Rate limit exceeded",
            {"Retry-After": "60"},
        )


def rate_limited(requests_per_minute: int = 60):
    """Parameterised rate-limit dependency factory.

    Usage:
        @router.post("/expensive", dependencies=[Depends(rate_limited(10))])
        async def expensive_endpoint(): ...
    """
    async def _inner(
        current_user: User = Depends(get_current_user),
        redis: Redis = Depends(get_redis),
    ) -> None:
        await rate_limit(requests_per_minute, current_user, redis)

    return _inner
```
