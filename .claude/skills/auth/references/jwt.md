# JWT Patterns

## Access + Refresh Token Creation

```python
from datetime import datetime, timedelta, timezone
from jose import jwt
from pydantic import BaseModel

class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

def create_token_pair(user_id: int, family_id: str) -> TokenPair:
    """Issue a new access + refresh token pair for a user.

    Args:
        user_id: The authenticated user's primary key.
        family_id: UUID identifying the refresh token family (for theft detection).

    Returns:
        A TokenPair containing both tokens.
    """
    now = datetime.now(timezone.utc)

    access_payload = {
        "sub": str(user_id),
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=15),
    }
    refresh_payload = {
        "sub": str(user_id),
        "type": "refresh",
        "fam": family_id,          # family ID for rotation tracking
        "iat": now,
        "exp": now + timedelta(days=30),
    }

    return TokenPair(
        access_token=jwt.encode(access_payload, SECRET_KEY, algorithm=ALGORITHM),
        refresh_token=jwt.encode(refresh_payload, REFRESH_SECRET_KEY, algorithm=ALGORITHM),
    )
```

## Token Refresh Rotation with Theft Detection

```python
import uuid
from redis.asyncio import Redis

async def rotate_refresh_token(
    refresh_token: str,
    redis: Redis,
) -> TokenPair:
    """Rotate a refresh token, detecting family reuse (theft signal).

    Raises:
        HTTPException 401: If token is invalid, expired, or already used.
        HTTPException 401: If family was already rotated (theft detected — all tokens revoked).
    """
    try:
        payload = jwt.decode(refresh_token, REFRESH_SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid refresh token")

    if payload.get("type") != "refresh":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong token type")

    user_id = payload["sub"]
    family_id = payload["fam"]

    family_key = f"token_family:{family_id}"
    stored_token_hash = await redis.get(family_key)

    import hashlib
    current_hash = hashlib.sha256(refresh_token.encode()).hexdigest()

    if stored_token_hash is None:
        # Family already fully invalidated — reuse after revocation
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Refresh token reused")

    if stored_token_hash.decode() != current_hash:
        # Token from same family but not the latest — theft detected
        await redis.delete(family_key)  # Invalidate entire family
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token theft detected — please log in again")

    new_pair = create_token_pair(int(user_id), family_id)
    new_hash = hashlib.sha256(new_pair.refresh_token.encode()).hexdigest()

    # Store hash of new refresh token; TTL matches token expiry
    await redis.setex(family_key, 30 * 24 * 3600, new_hash)

    return new_pair
```

## Token Blacklisting (Redis-based)

```python
async def revoke_access_token(token: str, redis: Redis) -> None:
    """Add an access token to the Redis blacklist until its natural expiry."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return  # Already invalid, nothing to blacklist

    exp: int = payload["exp"]
    ttl = exp - int(datetime.now(timezone.utc).timestamp())
    if ttl > 0:
        jti = payload.get("jti", token[-16:])  # Use jti claim if present
        await redis.setex(f"blacklist:{jti}", ttl, "1")


async def is_token_blacklisted(token: str, redis: Redis) -> bool:
    """Return True if the access token has been explicitly revoked."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return True  # Treat invalid tokens as blacklisted

    jti = payload.get("jti", token[-16:])
    return await redis.exists(f"blacklist:{jti}") == 1
```

## Password Hashing with passlib/bcrypt

```python
from passlib.context import CryptContext

# rounds=12 is the production default — do NOT lower it
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


def hash_password(plain: str) -> str:
    """Hash a plain-text password using bcrypt.

    Runs synchronously — call from a thread pool in async contexts:
        hashed = await asyncio.get_running_loop().run_in_executor(None, hash_password, plain)
    """
    return pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Constant-time comparison of plain password against stored hash."""
    return pwd_context.verify(plain, hashed)


async def hash_password_async(plain: str) -> str:
    """Non-blocking bcrypt hash suitable for async FastAPI endpoints."""
    import asyncio
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, hash_password, plain)
```
