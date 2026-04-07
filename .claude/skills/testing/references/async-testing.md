# Async Testing Patterns

## FastAPI + AsyncClient

```python
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.database import get_db

@pytest_asyncio.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
```

## Testing WebSocket Endpoints

```python
# WebSocket testing uses sync TestClient (not async)
def test_websocket():
    from starlette.testclient import TestClient
    client = TestClient(app)
    with client.websocket_connect("/ws") as ws:
        ws.send_json({"type": "ping"})
        data = ws.receive_json()
        assert data["type"] == "pong"
```

## Testing Background Tasks

```python
@pytest.mark.asyncio
async def test_background_task(client):
    response = await client.post("/api/process", json={"data": "test"})
    assert response.status_code == 202

    # Wait for background task
    import asyncio
    await asyncio.sleep(0.1)

    result = await client.get(f"/api/process/{response.json()['task_id']}")
    assert result.json()["status"] == "completed"
```

## Testing with Timeouts

```python
@pytest.mark.asyncio
@pytest.mark.timeout(5)
async def test_slow_operation():
    result = await long_running_task()
    assert result is not None
```
