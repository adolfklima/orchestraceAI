# Redis Patterns

## Session Management

```python
import json
import uuid
from datetime import timedelta
from redis.asyncio import Redis
from pydantic import BaseModel

SESSION_TTL = int(timedelta(hours=24).total_seconds())
SESSION_PREFIX = "session:"


class SessionData(BaseModel):
    user_id: int
    roles: list[str]
    metadata: dict = {}


async def create_session(user_id: int, roles: list[str], redis: Redis) -> str:
    """Create a new server-side session and return the session ID.

    Store the session ID in an HttpOnly cookie — never expose it in the response body.
    """
    session_id = str(uuid.uuid4())
    data = SessionData(user_id=user_id, roles=roles)
    await redis.setex(
        f"{SESSION_PREFIX}{session_id}",
        SESSION_TTL,
        data.model_dump_json(),
    )
    return session_id


async def get_session(session_id: str, redis: Redis) -> SessionData | None:
    raw = await redis.get(f"{SESSION_PREFIX}{session_id}")
    if not raw:
        return None
    # Refresh TTL on access (sliding expiry)
    await redis.expire(f"{SESSION_PREFIX}{session_id}", SESSION_TTL)
    return SessionData.model_validate_json(raw)


async def delete_session(session_id: str, redis: Redis) -> None:
    await redis.delete(f"{SESSION_PREFIX}{session_id}")


async def invalidate_all_user_sessions(user_id: int, redis: Redis) -> int:
    """Revoke every active session for a user (e.g., on password change).

    Returns the number of sessions deleted.
    Requires a secondary index: a Redis Set of session IDs per user.
    """
    index_key = f"user_sessions:{user_id}"
    session_ids = await redis.smembers(index_key)
    if not session_ids:
        return 0

    keys = [f"{SESSION_PREFIX}{sid.decode()}" for sid in session_ids]
    deleted = await redis.delete(*keys, index_key)
    return deleted
```

## Rate Limiting (Sliding Window)

```python
import time
from redis.asyncio import Redis


async def sliding_window_rate_limit(
    redis: Redis,
    identifier: str,       # e.g. user ID or IP address
    limit: int,
    window_seconds: int,
) -> tuple[bool, int]:
    """Sliding window rate limiter using a Redis sorted set.

    Returns:
        (allowed, remaining) — True if the request is within the limit.
    """
    key = f"ratelimit:{identifier}:{window_seconds}s"
    now = time.time()
    window_start = now - window_seconds

    async with redis.pipeline(transaction=True) as pipe:
        pipe.zremrangebyscore(key, 0, window_start)
        pipe.zadd(key, {f"{now}:{id(object())}": now})
        pipe.zcard(key)
        pipe.expire(key, window_seconds + 1)
        results = await pipe.execute()

    count: int = results[2]
    allowed = count <= limit
    remaining = max(0, limit - count)
    return allowed, remaining
```

## Pub/Sub for Events

```python
import asyncio
import json
from redis.asyncio import Redis
from collections.abc import AsyncIterator


async def publish_event(redis: Redis, channel: str, payload: dict) -> None:
    """Publish a JSON event to a Redis channel."""
    await redis.publish(channel, json.dumps(payload, default=str))


async def subscribe_events(redis: Redis, channel: str) -> AsyncIterator[dict]:
    """Async generator that yields parsed events from a Redis channel.

    Usage:
        async for event in subscribe_events(redis, "orders"):
            await handle_order_event(event)
    """
    async with redis.pubsub() as pubsub:
        await pubsub.subscribe(channel)
        async for message in pubsub.listen():
            if message["type"] == "message":
                try:
                    yield json.loads(message["data"])
                except json.JSONDecodeError:
                    continue


# FastAPI SSE endpoint example
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

router = APIRouter()

@router.get("/events/stream")
async def event_stream(redis: Redis = Depends(get_redis)) -> StreamingResponse:
    async def generator():
        async for event in subscribe_events(redis, "app:events"):
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(generator(), media_type="text/event-stream")
```

## Sorted Sets for Leaderboards / Rankings

```python
from redis.asyncio import Redis
from pydantic import BaseModel


class LeaderboardEntry(BaseModel):
    rank: int
    user_id: str
    score: float


async def update_score(redis: Redis, board: str, user_id: str, delta: float) -> float:
    """Increment a user's score and return their new total."""
    return await redis.zincrby(board, delta, user_id)


async def set_score(redis: Redis, board: str, user_id: str, score: float) -> None:
    """Overwrite a user's score (e.g., after recalculation)."""
    await redis.zadd(board, {user_id: score})


async def get_top_n(redis: Redis, board: str, n: int = 10) -> list[LeaderboardEntry]:
    """Return the top N users with their rank and score (highest first)."""
    entries = await redis.zrevrange(board, 0, n - 1, withscores=True)
    return [
        LeaderboardEntry(rank=idx + 1, user_id=user_id.decode(), score=score)
        for idx, (user_id, score) in enumerate(entries)
    ]


async def get_user_rank(redis: Redis, board: str, user_id: str) -> int | None:
    """Return the 1-based rank of a user, or None if not on the board."""
    rank = await redis.zrevrank(board, user_id)
    return None if rank is None else rank + 1


async def get_surrounding_users(
    redis: Redis,
    board: str,
    user_id: str,
    window: int = 2,
) -> list[LeaderboardEntry]:
    """Return entries around a user (their neighborhood on the leaderboard)."""
    rank = await redis.zrevrank(board, user_id)
    if rank is None:
        return []

    start = max(0, rank - window)
    stop = rank + window
    entries = await redis.zrevrange(board, start, stop, withscores=True)
    return [
        LeaderboardEntry(rank=start + idx + 1, user_id=uid.decode(), score=score)
        for idx, (uid, score) in enumerate(entries)
    ]
```
