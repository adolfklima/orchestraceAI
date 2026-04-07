# Mocking Patterns

## AsyncMock

```python
from unittest.mock import AsyncMock, patch, MagicMock

# Mock async function
@pytest.mark.asyncio
async def test_external_api():
    with patch("app.services.api.fetch_data", new_callable=AsyncMock) as mock:
        mock.return_value = {"status": "ok"}
        result = await process_data()
        assert result["status"] == "ok"
        mock.assert_awaited_once()
```

## Mocking HTTP Requests

```python
# Using respx (recommended for httpx)
import respx

@respx.mock
@pytest.mark.asyncio
async def test_external_call():
    respx.get("https://api.example.com/data").mock(
        return_value=httpx.Response(200, json={"key": "value"})
    )
    result = await fetch_external_data()
    assert result["key"] == "value"
```

## FastAPI Dependency Override

```python
async def mock_get_current_user():
    return User(id=1, email="test@test.com", role="admin")

app.dependency_overrides[get_current_user] = mock_get_current_user
```

## Mocking Environment Variables

```python
@pytest.fixture
def env_vars(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///test.db")
    monkeypatch.setenv("SECRET_KEY", "test-secret")
```

## Mocking File System

```python
def test_read_config(tmp_path):
    config_file = tmp_path / "config.json"
    config_file.write_text('{"debug": true}')

    with patch("app.config.CONFIG_PATH", config_file):
        config = load_config()
        assert config["debug"] is True
```

## Spy (assert calls without replacing)

```python
@pytest.mark.asyncio
async def test_logging(mocker):
    spy = mocker.spy(logger, "info")
    await process_request(data)
    spy.assert_called_with("Processing request", extra={"data": data})
```
