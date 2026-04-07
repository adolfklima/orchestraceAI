# pgvector Patterns

## Setup

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

## Dimension Reference

| Provider | Model | Dimensions |
|----------|-------|------------|
| OpenAI | text-embedding-3-small | 1536 |
| OpenAI | text-embedding-3-large | 3072 |
| Cohere | embed-v3 | 1024 |
| Anthropic | (via Voyage) | 1024 |

## Index Types

```sql
-- HNSW (recommended for most cases)
CREATE INDEX ON documents USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

-- IVFFlat (faster builds, good for >1M rows)
CREATE INDEX ON documents USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

## Distance Functions

```python
# Cosine distance (most common for text)
Document.embedding.cosine_distance(query_vector)

# L2 distance (euclidean)
Document.embedding.l2_distance(query_vector)

# Inner product (for normalized vectors)
Document.embedding.max_inner_product(query_vector)
```

## Hybrid Search (vector + keyword)

```python
import re
from sqlalchemy import select, func, and_

# Escape LIKE metacharacters to prevent wildcard injection
safe_keyword = re.sub(r'([%_\\])', r'\\\1', keyword)

stmt = (
    select(Document)
    .where(
        and_(
            Document.content.ilike(f"%{safe_keyword}%"),
            Document.embedding.cosine_distance(query_vector) < 0.5
        )
    )
    .order_by(Document.embedding.cosine_distance(query_vector))
    .limit(10)
)
```
