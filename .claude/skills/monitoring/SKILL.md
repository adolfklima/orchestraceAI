---
name: monitoring
description: >
  Observability patterns with structured logging, metrics, and distributed tracing.
  Use for: logging setup, health checks, Prometheus metrics, OpenTelemetry, alerting.
  Triggers: logging, metrics, tracing, observability, health check, alert, Prometheus, structlog.
---

# Monitoring Skill

## Quick Pattern: Structured Logging

```python
import logging
import structlog

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
)

log = structlog.get_logger()

async def get_item(item_id: int) -> Item:
    log.info("item.fetch", item_id=item_id)
    item = await db.get(Item, item_id)
    if not item:
        log.warning("item.not_found", item_id=item_id)
        raise HTTPException(404)
    return item
```

## Quick Pattern: Health Check Endpoint

```python
from fastapi import APIRouter
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["health"])

@router.get("/health")
async def health(db: AsyncSession = Depends(get_db)) -> dict:
    try:
        await db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "error"
    return {"status": "ok", "db": db_status}
```

## Gotchas

1. **Log levels** — Use `DEBUG` only for dev; `INFO` for normal ops; `WARNING`/`ERROR` for actionable events. Never log at DEBUG in production by default.
2. **Structured vs unstructured** — Always use key=value pairs, never f-strings in log messages; unstructured logs cannot be queried.
3. **Cardinality explosion** — Never use user IDs, request IDs, or UUIDs as metric label values; use fixed-cardinality labels only.
4. **Sampling** — Enable trace sampling (e.g., 10%) for high-traffic services; 100% sampling will saturate exporters.
5. **Alert fatigue** — Alerts must be actionable and rare; page only on SLO breaches, not on symptoms that auto-recover.

## Related Skills
- FastAPI endpoint setup: `../fastapi-crud/SKILL.md`
- Docker/compose for exporters: `../docker/SKILL.md`

## For Details

- Structured logging & request ID propagation: `references/logging.md`
- Prometheus metrics & OpenTelemetry tracing: `references/metrics.md`
- SLOs, alert rules & runbook template: `references/alerting.md`
