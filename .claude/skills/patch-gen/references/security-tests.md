# Security Test Patterns

## SQL Injection Tests
```python
import pytest

class TestSQLInjection:
    PAYLOADS = [
        "' OR '1'='1",
        "'; DROP TABLE users; --",
        "1; SELECT * FROM users",
        "1 UNION SELECT * FROM passwords",
        "admin'--",
    ]

    @pytest.mark.parametrize("payload", PAYLOADS)
    def test_search_rejects_sqli(self, client, payload):
        response = client.get(f"/search?q={payload}")
        # Should not return all users or error with SQL syntax
        assert response.status_code in [200, 400]
        assert "syntax error" not in response.text.lower()
        assert len(response.json().get("results", [])) < 100

    def test_parameterized_query_used(self):
        # Verify code uses parameterized queries
        with open("app/db.py") as f:
            code = f.read()
            assert "f'" not in code or "execute" not in code
            assert "%s" in code or "?" in code or ":param" in code
```

## XSS Tests
```python
class TestXSS:
    PAYLOADS = [
        "<script>alert(1)</script>",
        "<img src=x onerror=alert(1)>",
        "javascript:alert(1)",
        "<svg onload=alert(1)>",
        "'-alert(1)-'",
    ]

    @pytest.mark.parametrize("payload", PAYLOADS)
    def test_comment_escapes_xss(self, client, payload):
        response = client.post("/comments", json={"text": payload})
        assert "<script>" not in response.text
        assert "onerror" not in response.text
        # Check stored comment is escaped
        get_resp = client.get("/comments")
        assert payload not in get_resp.text
```

## Authentication Tests
```python
class TestAuth:
    def test_login_rate_limiting(self, client):
        for i in range(10):
            client.post("/login", json={"user": "x", "pass": "wrong"})
        response = client.post("/login", json={"user": "x", "pass": "wrong"})
        assert response.status_code == 429

    def test_password_not_in_response(self, client, auth_headers):
        response = client.get("/users/me", headers=auth_headers)
        assert "password" not in response.text
        assert "hashed" not in response.text

    def test_session_invalidated_on_logout(self, client, auth_headers):
        client.post("/logout", headers=auth_headers)
        response = client.get("/protected", headers=auth_headers)
        assert response.status_code == 401
```

## Authorization Tests
```python
class TestAuthorization:
    def test_user_cannot_access_other_user_data(self, client, user1_headers, user2_id):
        response = client.get(f"/users/{user2_id}", headers=user1_headers)
        assert response.status_code == 403

    def test_idor_prevention(self, client, user_headers):
        # Try to access incrementing IDs
        for id in range(1, 100):
            response = client.get(f"/documents/{id}", headers=user_headers)
            if response.status_code == 200:
                assert response.json()["owner_id"] == current_user_id
```

## Path Traversal Tests
```python
class TestPathTraversal:
    PAYLOADS = [
        "../../../etc/passwd",
        "..\\..\\..\\windows\\system32\\config\\sam",
        "....//....//....//etc/passwd",
        "%2e%2e%2f%2e%2e%2f%2e%2e%2fetc%2fpasswd",
    ]

    @pytest.mark.parametrize("payload", PAYLOADS)
    def test_file_download_rejects_traversal(self, client, payload):
        response = client.get(f"/files/{payload}")
        assert response.status_code in [400, 403, 404]
        assert "root:" not in response.text
```

## SSRF Tests
```python
class TestSSRF:
    PAYLOADS = [
        "http://localhost:22",
        "http://127.0.0.1:6379",
        "http://169.254.169.254/latest/meta-data/",
        "http://[::1]:80",
        "file:///etc/passwd",
    ]

    @pytest.mark.parametrize("payload", PAYLOADS)
    def test_url_fetch_blocks_internal(self, client, payload):
        response = client.post("/fetch", json={"url": payload})
        assert response.status_code in [400, 403]
```
