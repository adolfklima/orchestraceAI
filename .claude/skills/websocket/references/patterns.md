# WebSocket Patterns Reference

## Room-Based Messaging

```python
# app/ws/manager.py
import asyncio
from collections import defaultdict
from dataclasses import dataclass, field
from fastapi import WebSocket
import structlog

log = structlog.get_logger()

@dataclass
class ConnectionManager:
    """Thread-safe WebSocket connection manager with room support."""
    _rooms: dict[str, set[WebSocket]] = field(default_factory=lambda: defaultdict(set))
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    async def connect(self, ws: WebSocket, room: str) -> None:
        await ws.accept()
        async with self._lock:
            self._rooms[room].add(ws)
        log.info("ws.connected", room=room, total=len(self._rooms[room]))

    async def disconnect(self, ws: WebSocket, room: str) -> None:
        async with self._lock:
            self._rooms[room].discard(ws)
            if not self._rooms[room]:
                del self._rooms[room]
        log.info("ws.disconnected", room=room)

    async def broadcast(
        self,
        room: str,
        data: dict,
        sender: WebSocket | None = None,
    ) -> None:
        """Broadcast to all connections in a room except sender."""
        async with self._lock:
            recipients = set(self._rooms.get(room, set()))

        dead: set[WebSocket] = set()
        await asyncio.gather(
            *[self._send(ws, data, dead) for ws in recipients if ws is not sender]
        )
        if dead:
            async with self._lock:
                self._rooms[room] -= dead

    async def send_to(self, ws: WebSocket, data: dict) -> None:
        """Send a message to a single connection."""
        try:
            await ws.send_json(data)
        except Exception as exc:
            log.warning("ws.send_failed", error=str(exc))

    @staticmethod
    async def _send(ws: WebSocket, data: dict, dead: set[WebSocket]) -> None:
        try:
            await ws.send_json(data)
        except Exception:
            dead.add(ws)
```

## Heartbeat / Ping-Pong

Keep connections alive through idle-killing proxies and NAT gateways:

```python
# app/ws/heartbeat.py
import asyncio
from fastapi import WebSocket, WebSocketDisconnect

HEARTBEAT_INTERVAL = 30  # seconds
HEARTBEAT_TIMEOUT = 10   # seconds to wait for pong

async def run_with_heartbeat(ws: WebSocket, handler) -> None:
    """Wrap a WebSocket handler with server-initiated ping/pong."""
    heartbeat_task = asyncio.create_task(_heartbeat(ws))
    try:
        await handler(ws)
    finally:
        heartbeat_task.cancel()
        try:
            await heartbeat_task
        except asyncio.CancelledError:
            pass

async def _heartbeat(ws: WebSocket) -> None:
    while True:
        await asyncio.sleep(HEARTBEAT_INTERVAL)
        try:
            pong = await asyncio.wait_for(
                ws.send_json({"type": "ping"}),
                timeout=HEARTBEAT_TIMEOUT,
            )
        except (asyncio.TimeoutError, Exception):
            await ws.close(code=1001)  # Going Away
            return
```

Client-side: respond to `{"type": "ping"}` with `{"type": "pong"}`.

## Binary Data Streaming

```python
@router.websocket("/ws/stream/{session_id}")
async def stream_binary(websocket: WebSocket, session_id: str) -> None:
    await websocket.accept()
    try:
        while True:
            # Receive binary frame (e.g., audio chunk, image)
            chunk: bytes = await websocket.receive_bytes()
            processed = await process_chunk(chunk)
            await websocket.send_bytes(processed)
    except WebSocketDisconnect:
        pass
    except Exception as exc:
        log.error("ws.stream_error", session_id=session_id, error=str(exc))
        await websocket.close(code=1011)  # Internal Error
```

## Error Handling & Reconnection with Exponential Backoff

Server — always close with a meaningful code:

```python
# WebSocket close codes (RFC 6455)
WS_NORMAL_CLOSURE     = 1000
WS_GOING_AWAY         = 1001
WS_INTERNAL_ERROR     = 1011
WS_UNAUTHORIZED       = 4001  # custom application code
WS_ROOM_NOT_FOUND     = 4004
```

Client-side reconnection (TypeScript):

```typescript
class ReconnectingWebSocket {
  private ws: WebSocket | null = null;
  private attempt = 0;
  private readonly maxDelay = 30_000;

  constructor(private readonly url: string) {
    this.connect();
  }

  private connect(): void {
    this.ws = new WebSocket(this.url);
    this.ws.onopen = () => { this.attempt = 0; };
    this.ws.onclose = (ev) => {
      if (ev.code === 4001) return; // auth failure — do not retry
      const delay = Math.min(1000 * 2 ** this.attempt, this.maxDelay);
      const jitter = Math.random() * 1000;
      setTimeout(() => this.connect(), delay + jitter);
      this.attempt++;
    };
  }
}
```
