# Docker Compose Patterns

## Full Stack (FastAPI + PostgreSQL + Redis + Nginx)

```yaml
services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - api

  api:
    build:
      context: .
      target: prod
    environment:
      - DATABASE_URL=postgresql+asyncpg://postgres:${DB_PASSWORD}@db:5432/app
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy

  db:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_DB: app
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    command: redis-server --requirepass ${REDIS_PASSWORD:?required}
    healthcheck:
      test: ["CMD", "redis-cli", "-a", "${REDIS_PASSWORD}", "ping"]
      interval: 5s

volumes:
  pgdata:
```

## Development Override

```yaml
# docker-compose.override.yml (auto-loaded in dev)
services:
  api:
    build:
      target: dev
    volumes:
      - .:/app
    ports:
      - "8000:8000"
      - "127.0.0.1:5678:5678"  # debugpy — localhost only, NEVER expose in production

  db:
    ports:
      - "5432:5432"
```

## Common Commands

```bash
# Start all
docker compose up -d

# Rebuild specific service
docker compose up -d --build api

# View logs
docker compose logs -f api

# Run one-off command
docker compose exec api pytest

# Stop and remove volumes
docker compose down -v
```
