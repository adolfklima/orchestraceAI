# Metrics & Tracing Reference

## Prometheus Client Setup

```python
# app/metrics.py
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import APIRouter
from fastapi.responses import Response

http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"],
)

http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint"],
    buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0],
)

active_connections = Gauge(
    "active_connections",
    "Number of active WebSocket connections",
)

router = APIRouter(tags=["metrics"])

@router.get("/metrics")
async def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
```

## Prometheus Middleware

```python
# app/middleware/metrics.py
import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from app.metrics import http_requests_total, http_request_duration_seconds

class PrometheusMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        duration = time.perf_counter() - start

        # Use route pattern, not raw path, to avoid cardinality explosion
        route = request.scope.get("route")
        endpoint = route.path if route else "unknown"

        http_requests_total.labels(
            method=request.method,
            endpoint=endpoint,
            status_code=response.status_code,
        ).inc()
        http_request_duration_seconds.labels(
            method=request.method,
            endpoint=endpoint,
        ).observe(duration)
        return response
```

## OpenTelemetry Instrumentation for FastAPI

```python
# app/telemetry.py
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace.sampling import TraceIdRatioBased

def configure_tracing(service_name: str, otlp_endpoint: str, sample_rate: float = 0.1) -> None:
    """Configure OpenTelemetry with OTLP exporter and ratio-based sampling."""
    resource = Resource.create({SERVICE_NAME: service_name})
    sampler = TraceIdRatioBased(sample_rate)
    provider = TracerProvider(resource=resource, sampler=sampler)
    provider.add_span_processor(
        BatchSpanProcessor(OTLPSpanExporter(endpoint=otlp_endpoint))
    )
    trace.set_tracer_provider(provider)

    FastAPIInstrumentor().instrument()
    SQLAlchemyInstrumentor().instrument()
    HTTPXClientInstrumentor().instrument()

# app/main.py
from app.telemetry import configure_tracing
configure_tracing(
    service_name="my-service",
    otlp_endpoint="http://otel-collector:4317",
    sample_rate=0.1,  # 10% sampling in production
)
```

## Custom Metrics: Counters, Histograms, Gauges

```python
from prometheus_client import Counter, Histogram, Gauge
import time

# Counter — monotonically increasing (errors, processed jobs)
items_processed = Counter("items_processed_total", "Items processed", ["queue"])
items_processed.labels(queue="default").inc()

# Histogram — measure distributions (request latency, payload size)
payload_size_bytes = Histogram(
    "payload_size_bytes",
    "Incoming payload size",
    buckets=[128, 512, 1024, 4096, 16384, 65536],
)
payload_size_bytes.observe(len(body))

# Gauge — current value (queue depth, cache size, active sessions)
queue_depth = Gauge("queue_depth", "Items waiting in queue", ["queue"])
queue_depth.labels(queue="default").set(42)

# Context manager for timing a code block
with http_request_duration_seconds.labels(method="GET", endpoint="/items").time():
    result = await fetch_items()
```

## Trace Context Propagation (Manual Spans)

```python
from opentelemetry import trace

tracer = trace.get_tracer(__name__)

async def process_order(order_id: int) -> None:
    with tracer.start_as_current_span("process_order") as span:
        span.set_attribute("order.id", order_id)
        try:
            await charge_payment(order_id)
            span.set_attribute("payment.status", "success")
        except PaymentError as exc:
            span.record_exception(exc)
            span.set_status(trace.StatusCode.ERROR, str(exc))
            raise
```
