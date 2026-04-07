# Semantic Caching

Semantic caching avoids redundant LLM calls by returning cached responses for semantically
equivalent queries (cosine similarity above a threshold), even when the exact text differs.

## pgvector + Redis for Embedding-Based Cache

```python
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import hashlib
import numpy as np
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from pgvector.sqlalchemy import Vector
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, DateTime, Float, func


class Base(DeclarativeBase):
    pass


class SemanticCacheEntry(Base):
    """Persistent semantic cache backed by pgvector for similarity search."""

    __tablename__ = "semantic_cache"

    id: Mapped[int] = mapped_column(primary_key=True)
    query_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    query_text: Mapped[str] = mapped_column()
    response_text: Mapped[str] = mapped_column()
    embedding = mapped_column(Vector(1536))             # Matches text-embedding-3-small
    similarity_threshold: Mapped[float] = mapped_column(Float, default=0.92)
    hit_count: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
```

## Cache Lookup by Vector Similarity

```python
@dataclass
class CacheResult:
    hit: bool
    response: str | None
    similarity: float | None
    cache_id: int | None


async def semantic_cache_lookup(
    query: str,
    query_embedding: list[float],
    db: AsyncSession,
    redis: Redis,
    similarity_threshold: float = 0.92,
    redis_ttl: int = 3600,
) -> CacheResult:
    """Look up a semantically similar cached response.

    Strategy:
    1. Check Redis for exact-match (fast path, O(1))
    2. Fall back to pgvector cosine similarity search (slow path)
    3. Warm Redis with the found result

    Args:
        query: Raw query text.
        query_embedding: Pre-computed embedding vector (len=1536).
        similarity_threshold: Cosine similarity floor (0.0–1.0); 0.92 is a good default.

    Returns:
        CacheResult with hit=True and response if a match is found.
    """
    query_hash = hashlib.sha256(query.encode()).hexdigest()
    redis_key = f"sem_cache:{query_hash}"

    # Fast path: exact query match in Redis
    cached = await redis.get(redis_key)
    if cached:
        data = json.loads(cached)
        return CacheResult(hit=True, response=data["response"], similarity=1.0, cache_id=data["id"])

    # Slow path: vector similarity in pgvector
    # Uses cosine distance operator (<=>); lower = more similar
    stmt = text("""
        SELECT id, response_text, 1 - (embedding <=> :embedding) AS similarity
        FROM semantic_cache
        WHERE expires_at IS NULL OR expires_at > NOW()
        ORDER BY embedding <=> :embedding
        LIMIT 1
    """)
    result = await db.execute(stmt, {"embedding": query_embedding})
    row = result.fetchone()

    if row and row.similarity >= similarity_threshold:
        # Warm Redis cache
        await redis.setex(redis_key, redis_ttl, json.dumps({"response": row.response_text, "id": row.id}))

        # Increment hit counter (fire and forget)
        await db.execute(
            text("UPDATE semantic_cache SET hit_count = hit_count + 1 WHERE id = :id"),
            {"id": row.id},
        )
        await db.commit()

        return CacheResult(hit=True, response=row.response_text, similarity=row.similarity, cache_id=row.id)

    return CacheResult(hit=False, response=None, similarity=row.similarity if row else None, cache_id=None)


async def semantic_cache_store(
    query: str,
    query_embedding: list[float],
    response: str,
    db: AsyncSession,
    redis: Redis,
    ttl_seconds: int | None = None,
    redis_ttl: int = 3600,
) -> int:
    """Store a query-response pair in the semantic cache.

    Returns:
        The ID of the newly created cache entry.
    """
    from datetime import timedelta

    query_hash = hashlib.sha256(query.encode()).hexdigest()
    expires_at = (
        datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)
        if ttl_seconds
        else None
    )

    entry = SemanticCacheEntry(
        query_hash=query_hash,
        query_text=query,
        response_text=response,
        embedding=query_embedding,
        expires_at=expires_at,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)

    # Warm Redis immediately
    redis_key = f"sem_cache:{query_hash}"
    await redis.setex(redis_key, redis_ttl, json.dumps({"response": response, "id": entry.id}))

    return entry.id
```

## TTL + Eviction Strategies for Vector Cache

```python
from enum import StrEnum

class EvictionPolicy(StrEnum):
    LRU = "lru"          # Evict least-recently used — good for general query caches
    LFU = "lfu"          # Evict least-frequently used — good for long-running services
    TTL = "ttl"          # Pure TTL-based — good for time-sensitive data (e.g. news, prices)
    HYBRID = "hybrid"    # TTL + LFU score — recommended for production


async def evict_expired_entries(db: AsyncSession) -> int:
    """Remove entries past their TTL from pgvector cache.

    Run as a scheduled task (e.g. every 15 minutes via APScheduler or a cron job).
    Returns the number of rows deleted.
    """
    result = await db.execute(
        text("DELETE FROM semantic_cache WHERE expires_at IS NOT NULL AND expires_at <= NOW() RETURNING id")
    )
    await db.commit()
    return result.rowcount


async def evict_low_value_entries(db: AsyncSession, min_hit_count: int = 1, keep_top_n: int = 10_000) -> int:
    """Evict entries that have never been hit and exceed the cache size target.

    Prioritises evicting never-hit entries first, then low-hit entries, keeping the
    most-hit `keep_top_n` entries regardless.

    Returns the number of rows deleted.
    """
    result = await db.execute(
        text("""
            DELETE FROM semantic_cache
            WHERE id IN (
                SELECT id FROM semantic_cache
                WHERE hit_count < :min_hit_count
                ORDER BY hit_count ASC, created_at ASC
                OFFSET :keep_top_n
            )
            RETURNING id
        """),
        {"min_hit_count": min_hit_count, "keep_top_n": keep_top_n},
    )
    await db.commit()
    return result.rowcount


# Redis config for volatile key eviction (set in redis.conf or via CONFIG SET):
# maxmemory 512mb
# maxmemory-policy allkeys-lfu        # evict least-frequently used when memory is full
# maxmemory-samples 10                # LFU accuracy (higher = more accurate, more CPU)
```
