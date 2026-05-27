import pytest


async def test_register_creates_tenant_and_user(client):
    response = await client.post("/api/v1/auth/register", json={
        "business_name": "Mi Barbería",
        "slug": "mi-barberia",
        "timezone": "America/Bogota",
        "email": "owner@barberia.com",
        "password": "SecurePass123!",
    })
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


async def test_register_duplicate_slug_fails(client):
    payload = {
        "business_name": "Otro Negocio",
        "slug": "slug-unico",
        "email": "a@a.com",
        "password": "SecurePass123!",
    }
    await client.post("/api/v1/auth/register", json=payload)
    payload["email"] = "b@b.com"
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 409


async def test_login_returns_tokens(client, user):
    response = await client.post("/api/v1/auth/login", json={
        "email": user.email,
        "password": "TestPass123!",
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


async def test_login_wrong_password_fails(client, user):
    response = await client.post("/api/v1/auth/login", json={
        "email": user.email,
        "password": "wrongpassword",
    })
    assert response.status_code == 401
