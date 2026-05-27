import pytest
from app.core.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token,
    decode_access_token,
)


def test_password_hashing():
    password = "MiPassword123!"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)


def test_access_token_roundtrip():
    data = {"sub": "user-uuid-123", "tenant_id": "tenant-uuid-456"}
    token = create_access_token(data)
    decoded = decode_access_token(token)
    assert decoded["sub"] == "user-uuid-123"
    assert decoded["tenant_id"] == "tenant-uuid-456"


def test_refresh_token_is_different_from_access():
    data = {"sub": "user-uuid-123"}
    access = create_access_token(data)
    refresh = create_refresh_token(data)
    assert access != refresh


def test_decode_invalid_token_raises():
    with pytest.raises(ValueError):
        decode_access_token("not-a-valid-token")


def test_decode_refresh_token_as_access_raises():
    data = {"sub": "user-uuid-123"}
    refresh = create_refresh_token(data)
    with pytest.raises(ValueError):
        decode_access_token(refresh)
