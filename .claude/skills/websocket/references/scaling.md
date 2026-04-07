# WebSocket Horizontal Scaling Reference

## Problem

A single `ConnectionManager` instance lives in process memory. When you run
multiple API replicas, a broadcast on instance A will not reach clients
connected to instance B. Solve this with a shared pub/sub backend.

## Redis Pub/Sub Adapter

```python
# app/ws/redis_manager.py
import asyncio
import json
from redis.asyncio import Redis
from fastapi import WebSocket
from app.ws.manager import ConnectionManager
import structlog

log = structlog.get_logger()

class RedisConnectionManager(ConnectionManager):
    """Extends ConnectionManager with Redis pub/sub for multi-instance broadcast."""

    def __init__(self, redis: Redis) -> None:
        super().__init__()
        self._redis = redis
        self._subscriber_tasks: dict[str, asyncio.Task] = {}

    async def connect(self, ws: WebSocket, room: str) -> None:
        await super().connect(ws, room)
        if room not in self._subscriber_tasks:
            self._subscriber_tasks[room] = asyncio.create_task(
                self._subscribe(room)
            )

    async def disconnect(self, ws: WebSocket, room: str) -> None:
        await super().disconnect(ws, room)
        # Cancel subscriber when room is empty
        if room not in self._rooms and room in self._subscriber_tasks:
            self._subscriber_tasks[room].cancel()
            del self._subscriber_tasks[room]

    async def broadcast(
        self,
        room: str,
        data: dict,
        sender: WebSocket | None = None,
    ) -> None:
        # Deliver locally first (low latency for same-instance clients)
        await super().broadcast(room, data, sender)
        # Publish to Redis so other instances deliver to their local connections
        await self._redis.publish(f"ws:room:{room}", json.dumps(data))

    async def _subscribe(self, room: str) -> None:
        """Listen for messages published by other instances and broadcast locally."""
        pubsub = self._redis.pubsub()
        await pubsub.subscribe(f"ws:room:{room}")
        try:
            async for message in pubsub.listen():
                if message["type"] != "message":
                    continue
                data = json.loads(message["data"])
                # Use super().broadcast to avoid re-publishing to Redis
                await super().broadcast(room, data)
        except asyncio.CancelledError:
            await pubsub.unsubscribe(f"ws:room:{room}")
        except Exception as exc:
            log.error("ws.redis_subscribe_error", room=room, error=str(exc))


# app/dependencies.py
from functools import lru_cache
from redis.asyncio import Redis
from app.ws.redis_manager import RedisConnectionManager

@lru_cache(maxsize=1)
def get_ws_manager() -> RedisConnectionManager:
    redis = Redis.from_url("redis://redis:6379/0", decode_responses=True)
    return RedisConnectionManager(redis)
```

## Socket.IO with Redis Adapter

For projects that prefer Socket.IO semantics (rooms, namespaces, acknowledgements):

```python
# requirements: python-socketio[asyncio_client] redis
import socketio
# socketio.AsyncRedisManager accepts a URL string directly

mgr = socketio.AsyncRedisManager("redis://redis:6379/0")
sio = socketio.AsyncServer(client_manager=mgr, async_mode="asgi")
app = socketio.ASGIApp(sio, other_asgi_app=fastapi_app)

@sio.event
async def join(sid: str, data: dict) -> None:
    room = data["room"]
    await sio.enter_room(sid, room)

@sio.event
async def message(sid: str, data: dict) -> None:
    room = data["room"]
    await sio.emit("message", data, room=room, skip_sid=sid)
```

## Load Balancer: Sticky Sessions

WebSocket connections are long-lived; without sticky sessions a client reconnect
may land on a different instance that has no local state.

**Nginx (ip_hash)**

```nginx
upstream api_ws {
    ip_hash;  # route same IP to same upstream
    server api1:8000;
    server api2:8000;
    server api3:8000;
}

server {
    location /ws/ {
        proxy_pass http://api_ws;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 3600s;  # keep alive for 1 hour
    }
}
```

**AWS ALB** — enable stickiness via target group attribute:

```hcl
resource "aws_lb_target_group" "api" {
  stickiness {
    type            = "lb_cookie"
    cookie_duration = 86400
    enabled         = true
  }
}
```

Note: With Redis pub/sub, sticky sessions are a performance optimisation, not a
correctness requirement — messages published to Redis will reach all instances.
