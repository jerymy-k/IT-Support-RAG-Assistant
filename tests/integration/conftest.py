import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.main import app
from app.db.base import Base
from app.db.session import DATABASE_URL, get_db
from app.models.user import User
from app.models.query import Query


@pytest.fixture(scope="session")
def test_engine():
    test_url = DATABASE_URL.set(
        database="ITSupportRAGAssistantTest"
    )

    engine = create_engine(test_url)

    with engine.connect() as connection:
        assert connection.execute(
            text("SELECT current_database()")
        ).scalar() == "ITSupportRAGAssistantTest"

    Base.metadata.create_all(engine)

    yield engine

    engine.dispose()


@pytest.fixture
def client(test_engine):

    with test_engine.begin() as connection:
        connection.execute(
            text("TRUNCATE TABLE queries, users RESTART IDENTITY")
        )

    def override_get_db():
        with Session(test_engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def auth_headers(client):
    user = {
        "email": "test@example.com",
        "password": "TestPassword123!"
    }

    client.post("/auth/register", json=user)

    response = client.post("/auth/login", json=user)

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}