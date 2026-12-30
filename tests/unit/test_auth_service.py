from unittest.mock import Mock

import pytest

from app.core.exceptions import AppException
from app.schemas.auth import RegisterRequest, LoginRequest
from app.services.auth_service import register_user, login_user


def test_register_user(monkeypatch):
    db = Mock()
    db.scalar.return_value = None

    monkeypatch.setattr(
        "app.services.auth_service.hash_password",
        lambda password: "hashed-password"
    )

    data = RegisterRequest(
        email="test@example.com",
        password="Test123456!"
    )

    user = register_user(db, data)

    assert user.email == "test@example.com"
    assert user.hashedpassword == "hashed-password"

    db.add.assert_called_once_with(user)
    db.commit.assert_called_once()


def test_duplicate_email():
    db = Mock()
    db.scalar.return_value = Mock()

    data = RegisterRequest(
        email="test@example.com",
        password="Test123456!"
    )

    with pytest.raises(AppException) as exc:
        register_user(db, data)

    assert exc.value.status_code == 409


def test_login_unknown_user():
    db = Mock()
    db.scalar.return_value = None

    data = LoginRequest(
        email="test@example.com",
        password="Test123456!"
    )

    with pytest.raises(AppException) as exc:
        login_user(db, data)

    assert exc.value.status_code == 401


def test_successful_login(monkeypatch):
    db = Mock()

    db.scalar.return_value = Mock(
        id=1,
        isactive=True,
        hashedpassword="hashed-password"
    )

    monkeypatch.setattr(
        "app.services.auth_service.verify_password",
        lambda *args: True
    )

    monkeypatch.setattr(
        "app.services.auth_service.create_access_token",
        lambda user_id: "fake-token"
    )

    result = login_user(
        db,
        LoginRequest(
            email="test@example.com",
            password="Test123456!"
        )
    )

    assert result["access_token"] == "fake-token"
    assert result["token_type"] == "bearer"