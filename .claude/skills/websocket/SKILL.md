---
name: websocket
description: >
  Real-time bidirectional communication with FastAPI WebSockets and connection management.
  Use for: chat, live updates, notifications, streaming, pub/sub, real-time dashboards.
  Triggers: websocket, WebSocket, real-time, live, broadcast, pub/sub, chat, streaming.
---

# WebSocket Skill

## Quick Pattern: FastAPI WebSocket Endpoint

```python
from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect
from app.ws.manager import ConnectionManager

router = APIRouter(tags=["ws"])
manager = ConnectionManager()

@router.websocket("/ws/{room_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    room_id: str,
    token: str = Query(...),
) -> None:
    user = await authenticate_ws_token(token)
    if not user:
        await websocket.close(code=4001)
        return
    await manager.connect(websocket, room_id)
    try:
        while True:
            data = await websocket.receive_json()
            await manager.broadcast(room_id, data, sender=websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket, room_id)
```

See `references/patterns.md` for the production `ConnectionManager` with `asyncio.Lock`, `asyncio.gather` broadcast, and room cleanup.

## Gotchas

1. **Connection lifecycle** — Always handle `WebSocketDisconnect` and clean up the connection from the manager; leaked connections exhaust file descriptors.
2. **Heartbeat** — Send server-side pings every 30s; clients behind proxies/load balancers will drop idle connections silently after ~60s.
3. **Auth on connect** — Authenticate via query param or first message before `accept()`; HTTP headers are not reliably forwarded by all proxies.
4. **Broadcast performance** — For rooms with 1000+ clients, broadcasting in a loop blocks the event loop; use `asyncio.gather` or push to Redis pub/sub.
5. **Reconnection** — Clients must implement exponential backoff (start 1s, max 30s, jitter); the server must not assume a reconnect is a new session.

## Related Skills
- Redis pub/sub for multi-instance scaling: `../caching/SKILL.md`

## For Details

- Room messaging, heartbeat, binary streaming, reconnection: `references/patterns.md`
- Redis adapter & horizontal scaling: `references/scaling.md`
