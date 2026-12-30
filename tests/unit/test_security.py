import jwt
import pytest

from app.core.config import settings
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


def test_password_hashing():
    password = "TestPassword123!"
    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)


def test_password_salt():
    assert hash_password("Test123!") != hash_password("Test123!")


def test_valid_jwt():
    token = create_access_token(1)

    payload = decode_access_token(token)

    assert payload["sub"] == "1"
    assert "iat" in payload
    assert "exp" in payload


def test_expired_jwt(monkeypatch):
    monkeypatch.setattr(settings, "jwt_expire_minutes", -1)

    token = create_access_token(1)

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_invalid_jwt():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid-token")