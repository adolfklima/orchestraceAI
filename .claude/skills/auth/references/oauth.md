# OAuth 2.1 Patterns

## Authorization Code + PKCE Flow

```python
import hashlib
import secrets
import base64
from urllib.parse import urlencode

def generate_pkce_pair() -> tuple[str, str]:
    """Generate a PKCE code_verifier and code_challenge pair.

    Returns:
        (code_verifier, code_challenge) — verifier is secret, challenge is sent to auth server.
    """
    code_verifier = secrets.token_urlsafe(64)
    digest = hashlib.sha256(code_verifier.encode()).digest()
    code_challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    return code_verifier, code_challenge


def build_authorization_url(
    auth_endpoint: str,
    client_id: str,
    redirect_uri: str,
    scopes: list[str],
    code_challenge: str,
    state: str,
) -> str:
    """Build the redirect URL for the OAuth 2.1 authorization request."""
    params = {
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": " ".join(scopes),
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }
    return f"{auth_endpoint}?{urlencode(params)}"
```

## FastAPI OAuth2 Setup

```python
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse
import httpx

app = FastAPI()

# In-flight PKCE state store (use Redis in production)
_pkce_store: dict[str, str] = {}  # state -> code_verifier

@app.get("/auth/login")
async def oauth_login(request: Request) -> RedirectResponse:
    state = secrets.token_urlsafe(32)
    code_verifier, code_challenge = generate_pkce_pair()
    _pkce_store[state] = code_verifier  # Replace with: await redis.setex(state, 600, code_verifier)

    url = build_authorization_url(
        auth_endpoint="https://provider.example.com/oauth/authorize",
        client_id=settings.OAUTH_CLIENT_ID,
        redirect_uri=str(request.url_for("oauth_callback")),
        scopes=["openid", "email", "profile"],
        code_challenge=code_challenge,
        state=state,
    )
    return RedirectResponse(url)


@app.get("/auth/callback")
async def oauth_callback(code: str, state: str) -> dict:
    code_verifier = _pkce_store.pop(state, None)
    if not code_verifier:
        raise HTTPException(400, "Invalid or expired state parameter")

    async with httpx.AsyncClient() as client:
        token_response = await client.post(
            "https://provider.example.com/oauth/token",
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": "https://yourapp.com/auth/callback",
                "client_id": settings.OAUTH_CLIENT_ID,
                "code_verifier": code_verifier,
            },
        )
        token_response.raise_for_status()
        tokens = token_response.json()

    # Exchange provider token for internal JWT pair
    user_info = await fetch_user_info(tokens["access_token"])
    user = await upsert_user(user_info, db)
    return create_token_pair(user.id, family_id=secrets.token_urlsafe(16))
```

## Social Login: Google + GitHub Integration Pattern

```python
from pydantic import BaseModel

class OAuthUserInfo(BaseModel):
    provider: str
    provider_user_id: str
    email: str
    name: str | None = None
    avatar_url: str | None = None


async def fetch_google_user(access_token: str) -> OAuthUserInfo:
    async with httpx.AsyncClient() as client:
        r = await client.get(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        r.raise_for_status()
        data = r.json()
    return OAuthUserInfo(
        provider="google",
        provider_user_id=data["sub"],
        email=data["email"],
        name=data.get("name"),
        avatar_url=data.get("picture"),
    )


async def fetch_github_user(access_token: str) -> OAuthUserInfo:
    async with httpx.AsyncClient() as client:
        headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/vnd.github+json"}
        user_r = await client.get("https://api.github.com/user", headers=headers)
        email_r = await client.get("https://api.github.com/user/emails", headers=headers)
        user_r.raise_for_status()
        data = user_r.json()
        emails = email_r.json() if email_r.is_success else []

    primary_email = next((e["email"] for e in emails if e.get("primary") and e.get("verified")), None)
    return OAuthUserInfo(
        provider="github",
        provider_user_id=str(data["id"]),
        email=primary_email or data.get("email", ""),
        name=data.get("name"),
        avatar_url=data.get("avatar_url"),
    )


async def upsert_user(info: OAuthUserInfo, db: AsyncSession) -> User:
    """Find or create a user from OAuth provider info."""
    from sqlalchemy import select

    stmt = select(User).where(
        User.oauth_provider == info.provider,
        User.oauth_provider_id == info.provider_user_id,
    )
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        user = User(
            email=info.email,
            name=info.name,
            avatar_url=info.avatar_url,
            oauth_provider=info.provider,
            oauth_provider_id=info.provider_user_id,
            is_active=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    return user
```
