# Structured Logging Reference

## structlog Setup with JSON Output

```python
# app/logging_config.py
import logging
import sys
import structlog

def configure_logging(log_level: str = "INFO") -> None:
    """Configure structlog with JSON output suitable for log aggregators."""
    shared_processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.processors.JSONRenderer(),
        ],
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)
```

## Request ID Propagation (Middleware)

```python
# app/middleware/request_id.py
import uuid
import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

REQUEST_ID_HEADER = "X-Request-ID"

class RequestIDMiddleware(BaseHTTPMiddleware):
    """Attach a request ID to every request and bind it to the log context."""

    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = request.headers.get(REQUEST_ID_HEADER) or str(uuid.uuid4())
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
        )
        response = await call_next(request)
        response.headers[REQUEST_ID_HEADER] = request_id
        return response

# app/main.py
app.add_middleware(RequestIDMiddleware)
```

## Log Correlation Across Services

Propagate `X-Request-ID` in outgoing HTTP calls so distributed traces can be
correlated by request ID even without a full tracing backend:

```python
# app/http_client.py
import httpx
import structlog
from structlog.contextvars import get_contextvars

def get_http_client() -> httpx.AsyncClient:
    """Return an AsyncClient that forwards the current request ID."""

    class ContextHeadersTransport(httpx.AsyncHTTPTransport):
        async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
            ctx = get_contextvars()
            if rid := ctx.get("request_id"):
                request.headers["X-Request-ID"] = rid
            return await super().handle_async_request(request)

    return httpx.AsyncClient(transport=ContextHeadersTransport())
```

## Python logging.ini / pyproject.toml Config

```toml
# pyproject.toml — disable noisy third-party loggers
[tool.logging]
version = 1
disable_existing_loggers = false

[tool.logging.loggers.uvicorn]
level = "WARNING"

[tool.logging.loggers."sqlalchemy.engine"]
level = "WARNING"  # set to DEBUG only for query tracing sessions
```

```python
# Programmatic equivalent
import logging
logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
```
