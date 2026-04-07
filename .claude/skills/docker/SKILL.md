---
name: docker
description: >
  Dockerfile best practices, multi-stage builds, docker-compose, security hardening.
  Use for: containerization, Docker builds, compose setups, image optimization.
  Triggers: Docker, Dockerfile, container, compose, image, multi-stage.
---

# Docker Skill

## Quick Pattern: Multi-Stage Python Dockerfile

```dockerfile
# Build stage
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Runtime stage
FROM python:3.11-slim
WORKDIR /app
RUN addgroup --system app && adduser --system --ingroup app app
COPY --from=builder /install /usr/local
COPY . .
USER app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Quick Pattern: docker-compose (FastAPI + PostgreSQL + pgvector)

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql+asyncpg://postgres:${DB_PASSWORD:?required}@db:5432/app
    depends_on:
      db:
        condition: service_healthy

  db:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_DB: app
      POSTGRES_PASSWORD: ${DB_PASSWORD:?required}
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5

volumes:
  pgdata:
```

## Gotchas

1. **COPY order** — Copy `requirements.txt` first, then code. Changing code won't invalidate pip cache
2. **Running as root** — Always create a non-root user with `adduser`, switch with `USER`
3. **Image size** — Use `-slim` or `alpine` base, `--no-cache-dir` for pip
4. **Secrets in layers** — Never `COPY .env`, use build args or runtime env vars
5. **Layer caching** — Put least-changing layers first (deps before code)
6. **Healthcheck** — Use stdlib `urllib.request`, not `httpx` (may not be in image)

## Related Skills
- Database compose setup: `../database/SKILL.md`
- CI Docker build: `../ci-cd/SKILL.md`

## For Details

- Multi-stage patterns: `references/multi-stage.md`
- Security hardening: `references/security.md`
- Compose patterns: `references/compose.md`
