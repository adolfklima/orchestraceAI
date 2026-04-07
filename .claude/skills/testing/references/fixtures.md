# Fixture Patterns

## Scope Levels

```python
@pytest.fixture(scope="session")    # Once per test session
@pytest.fixture(scope="module")     # Once per test file
@pytest.fixture(scope="class")      # Once per test class
@pytest.fixture(scope="function")   # Once per test function (default)
```

## Factory Fixtures

```python
@pytest.fixture
def create_user(db_session):
    async def _create(email="test@example.com", role="user"):
        user = User(email=email, role=role)
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        return user
    return _create

@pytest.mark.asyncio
async def test_admin_access(create_user):
    admin = await create_user(email="admin@test.com", role="admin")
    assert admin.role == "admin"
```

## Auth Client Fixture

```python
@pytest_asyncio.fixture
async def auth_client(client, create_user):
    user = await create_user()
    token = create_access_token({"sub": str(user.id)})
    client.headers["Authorization"] = f"Bearer {token}"
    yield client
```

## Temp File Fixture

```python
@pytest.fixture
def temp_config(tmp_path):
    config = tmp_path / "config.yaml"
    config.write_text("debug: true\nport: 8000")
    yield config
```

## Database Cleanup Strategies

```python
# Strategy 1: Transaction rollback (fastest)
@pytest_asyncio.fixture
async def db(engine):
    conn = await engine.connect()
    trans = await conn.begin()
    session = async_sessionmaker(bind=conn)()
    yield session
    await trans.rollback()
    await conn.close()

# Strategy 2: Truncate tables (for integration tests)
@pytest_asyncio.fixture
async def db(engine):
    async with async_sessionmaker(engine)() as session:
        yield session
        for table in reversed(Base.metadata.sorted_tables):
            await session.execute(text(f"TRUNCATE {table.name} CASCADE"))
        await session.commit()
```
