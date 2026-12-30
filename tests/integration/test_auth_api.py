from sqlalchemy import update, select
from sqlalchemy.orm import Session

from app.models.user import User
from app.core.security import verify_password


USER = {
    "email": "test@example.com",
    "password": "TestPassword123!"
}


def test_register_login_me(client):
    response = client.post("/auth/register", json=USER)

    assert response.status_code == 201
    assert response.json()["email"] == USER["email"]
    assert "hashedpassword" not in response.json()

    response = client.post("/auth/login", json=USER)

    assert response.status_code == 200

    token = response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == USER["email"]


def test_duplicate_registration(client):
    client.post("/auth/register", json=USER)

    response = client.post("/auth/register", json=USER)

    assert response.status_code == 409


def test_wrong_password(client):
    client.post("/auth/register", json=USER)

    response = client.post("/auth/login", json={
        "email": USER["email"],
        "password": "wrong-password"
    })

    assert response.status_code == 401


def test_protected_endpoint(client):
    assert client.get("/auth/me").status_code == 401

    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401

def test_disabled_account(client, test_engine):
    client.post("/auth/register", json=USER)

    token = client.post(
        "/auth/login", json=USER
    ).json()["access_token"]

    with test_engine.begin() as connection:
        connection.execute(
            update(User)
            .where(User.email == USER["email"])
            .values(isactive=False)
        )

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403

    response = client.post("/auth/login", json=USER)

    assert response.status_code == 403


def test_password_stored_as_hash(client, test_engine):
    client.post("/auth/register", json=USER)

    with Session(test_engine) as db:
        user = db.scalar(
            select(User).where(User.email == USER["email"])
        )

        assert user.hashedpassword != USER["password"]
        assert verify_password(
            USER["password"],
            user.hashedpassword
        )