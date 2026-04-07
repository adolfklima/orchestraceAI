---
name: caching
description: >
  Redis caching patterns for FastAPI: cache-aside, distributed locks, sessions, rate limiting,
  pub/sub, and semantic (vector) caching with pgvector.
  Use for: response caching, session storage, rate limiting, real-time events, leaderboards.
  Triggers: cache, Redis, caching, invalidation, session, rate limit, pub/sub, TTL, lock.
---

# Caching Skill

## Quick Pattern: Cache-Aside with Redis + FastAPI

```python
import json
from redis.asyncio import Redis
from fastapi import Depends

async def get_cached_or_fetch(
    key: str,
    fetch_fn,
    redis: Redis = Depends(get_redis),
    ttl: int = 300,
):
    cached = await redis.get(key)
    if cached:
        return json.loads(cached)

    value = await fetch_fn()
    await redis.setex(key, ttl, json.dumps(value, default=str))
    return value
```

## Quick Pattern: Distributed Lock

```python
import uuid
from contextlib import asynccontextmanager
from redis.asyncio import Redis

@asynccontextmanager
async def redis_lock(redis: Redis, lock_key: str, timeout: int = 10):
    """Acquire a Redis lock; raise RuntimeError if unavailable.

    Prevents thundering herd on cache misses for expensive recomputations.
    """
    token = str(uuid.uuid4())
    acquired = await redis.set(lock_key, token, nx=True, ex=timeout)
    if not acquired:
        raise RuntimeError(f"Could not acquire lock: {lock_key}")
    try:
        yield
    finally:
        # Release only if we still own the lock (atomic Lua script)
        script = "if redis.call('get', KEYS[1]) == ARGV[1] then return redis.call('del', KEYS[1]) else return 0 end"
        await redis.eval(script, 1, lock_key, token)
```

## Gotchas

1. **Cache invalidation** — Invalidate on write, not on a fixed schedule; use event-driven invalidation (DB trigger or service event) rather than polling
2. **Thundering herd** — On cache miss, use a distributed lock so only one request recomputes; others wait and read the freshly cached value
3. **Serialization** — Pydantic models must be serialized with `model.model_dump_json()`, not `json.dumps(model)` — unserializable fields (datetime, UUID) silently corrupt without `default=str`
4. **TTL strategy** — Use short TTLs (60-300 s) for mutable data; add jitter (`ttl + random.randint(0, 30)`) to prevent mass simultaneous expiry
5. **Connection pooling** — Create one `redis.asyncio.Redis` instance at startup with `max_connections=20`; never create a new connection per request

## Related Skills
- Database queries to cache: `../database/SKILL.md`
- Metrics and cache hit-rate dashboards: `../monitoring/SKILL.md`

## For Details

- Session management, rate limiting, pub/sub, leaderboards: `references/redis-patterns.md`
- Semantic (embedding-based) caching with pgvector: `references/semantic-cache.md`
