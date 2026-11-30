from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.config import settings


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_register_returns_public_user(client):
    response = client.post("/auth/register", json={"full_name": "  Jane Doe ", "email": "Jane@Example.com", "password": "secret123"})
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "jane@example.com"
    assert body["full_name"] == "Jane Doe"
    assert body["role"] == "user"
    assert body["created_at"].endswith("Z") or body["created_at"].endswith("+00:00")
    assert "password" not in body and "hashed_password" not in body


def test_register_duplicate_email(client):
    response = client.post("/auth/register", json={"full_name": "Copy", "email": "READER@booknest.dev", "password": "secret123"})
    assert response.status_code == 409
    assert response.json() == {"detail": "Email already registered"}


@pytest.mark.parametrize(
    "payload, field",
    [
        ({"full_name": "", "email": "a@b.co", "password": "secret123"}, "full_name"),
        ({"full_name": "   ", "email": "a@b.co", "password": "secret123"}, "full_name"),
        ({"full_name": "A", "email": "not-an-email", "password": "secret123"}, "email"),
        ({"full_name": "A", "email": "a@b.co", "password": "short"}, "password"),
        ({"full_name": "A", "email": "a@b.co"}, "password"),
    ],
)
def test_register_validation(client, payload, field):
    response = client.post("/auth/register", json=payload)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


def test_register_then_login(client):
    client.post("/auth/register", json={"full_name": "Jane", "email": "jane@example.com", "password": "secret123"})
    response = client.post("/auth/login", data={"username": "JANE@example.com ", "password": "secret123"})
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"


def test_login_sets_sub_and_exp(client):
    token = client.post("/auth/login", data={"username": "reader@booknest.dev", "password": "reader123"}).json()["access_token"]
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    assert payload["sub"] == "2"
    assert payload["exp"] > datetime.now(timezone.utc).timestamp()


@pytest.mark.parametrize("email, password", [("reader@booknest.dev", "wrong-pass"), ("nobody@booknest.dev", "reader123")])
def test_login_wrong_credentials(client, email, password):
    response = client.post("/auth/login", data={"username": email, "password": password})
    assert response.status_code == 401
    assert response.json() == {"detail": "Incorrect email or password"}


def test_login_requires_form_data(client):
    response = client.post("/auth/login", json={"username": "reader@booknest.dev", "password": "reader123"})
    assert response.status_code == 422


def test_me(client, reader_headers):
    response = client.get("/auth/me", headers=reader_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "reader@booknest.dev"


def test_me_admin_role(client, admin_headers):
    assert client.get("/auth/me", headers=admin_headers).json()["role"] == "admin"


def test_me_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_me_with_bad_token(client):
    response = client.get("/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Could not validate credentials"}


def test_me_with_expired_token(client):
    expired = jwt.encode({"sub": "2", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)}, settings.secret_key, algorithm=settings.algorithm)
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401


def test_me_for_deleted_user(client):
    token = jwt.encode({"sub": "999", "exp": datetime.now(timezone.utc) + timedelta(minutes=5)}, settings.secret_key, algorithm=settings.algorithm)
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_cors_allows_frontend(client):
    response = client.options(
        "/auth/login",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"},
    )
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
