---
name: testing
description: >
  pytest patterns with fixtures, mocking, async testing, and coverage.
  Use for: unit tests, integration tests, FastAPI testing, TDD.
  Triggers: test, pytest, fixture, mock, coverage, TDD, conftest.
---

# Testing Skill

## Quick Pattern: Test + Fixture

```python
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

@pytest.mark.asyncio
async def test_get_items(client: AsyncClient):
    response = await client.get("/api/items")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
```

## Quick Pattern: conftest.py

```python
# tests/conftest.py
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

TEST_DB = os.environ.get("TEST_DATABASE_URL", "postgresql+asyncpg://test:test@localhost/test_db")

@pytest_asyncio.fixture(scope="session")
async def engine():
    engine = create_async_engine(TEST_DB)
    yield engine
    await engine.dispose()

@pytest_asyncio.fixture
async def db_session(engine):
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    async with async_session() as session:
        yield session
        await session.rollback()
```

## Quick Pattern: Mocking

```python
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_send_email():
    with patch("app.services.email.send", new_callable=AsyncMock) as mock_send:
        mock_send.return_value = True
        result = await notify_user(user_id=1)
        assert result is True
        mock_send.assert_called_once()
```

## Parametrized Tests

```python
@pytest.mark.parametrize("input,expected", [
    ("valid@email.com", True),
    ("invalid", False),
    ("", False),
    ("a@b.c", True),
])
def test_validate_email(input, expected):
    assert validate_email(input) == expected
```

## Gotchas

1. **Async fixtures** — Use `@pytest_asyncio.fixture`, not `@pytest.fixture` for async
2. **Event loop scope** — Set `asyncio_default_fixture_loop_scope = "function"` for test isolation
3. **Test isolation** — Always rollback DB transactions in fixtures, never commit test data
4. **Dependency overrides** — Use `app.dependency_overrides[get_db] = override_get_db` for FastAPI
5. **Coverage gaps** — Use `--cov-fail-under=80` to enforce minimum coverage

## Related Skills
- Database fixtures/sessions: `../database/SKILL.md`
- CI coverage reporting: `../ci-cd/SKILL.md`

## For Details

- Fixture patterns: `references/fixtures.md`
- Async testing: `references/async-testing.md`
- Mocking patterns: `references/mocking.md`
- Coverage check: `scripts/validate_coverage.sh`
