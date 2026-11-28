import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.database import Base, get_db
from api.main import app
from api.models import User


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "test-only-signing-secret-with-32-chars")
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_registration_hashes_password_and_does_not_return_hash(client):
    response = client.post(
        "/api/auth/register",
        json={"name": "  Sam Example ", "email": "SAM@example.com", "password": "secure-pass-123"},
    )
    assert response.status_code == 201
    assert response.json()["email"] == "sam@example.com"
    assert response.json()["name"] == "Sam Example"
    assert "hashed_password" not in response.json()

    db_override = app.dependency_overrides[get_db]
    db = next(db_override())
    user = db.scalar(select(User).where(User.email == "sam@example.com"))
    assert user is not None
    assert user.hashed_password != "secure-pass-123"
    assert user.hashed_password.startswith("$argon2")
    db.close()


def test_duplicate_registration_and_invalid_registration_are_rejected(client):
    payload = {"name": "Sam", "email": "sam@example.com", "password": "secure-pass-123"}
    assert client.post("/api/auth/register", json=payload).status_code == 201
    assert client.post("/api/auth/register", json=payload).status_code == 409
    payload["email"] = "not-an-email"
    assert client.post("/api/auth/register", json=payload).status_code == 422
    payload["email"] = "valid@example.com"
    payload["password"] = "short"
    assert client.post("/api/auth/register", json=payload).status_code == 422


def test_login_me_and_stateless_logout(client):
    client.post(
        "/api/auth/register",
        json={"name": "Sam", "email": "sam@example.com", "password": "secure-pass-123"},
    )
    bad_login = client.post(
        "/api/auth/login", json={"email": "sam@example.com", "password": "wrong-password"}
    )
    assert bad_login.status_code == 401

    login = client.post(
        "/api/auth/login", json={"email": "SAM@example.com", "password": "secure-pass-123"}
    )
    assert login.status_code == 200
    token_data = login.json()
    assert token_data["token_type"] == "bearer"
    assert token_data["expires_in"] > 0
    assert "hashed_password" not in token_data
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "sam@example.com"
    assert "hashed_password" not in me.json()

    logout = client.post("/api/auth/logout", headers=headers)
    assert logout.status_code == 200
    assert "Discard the access token" in logout.json()["message"]


@pytest.mark.parametrize("authorization", [None, "Bearer invalid-token"])
def test_me_rejects_missing_or_invalid_tokens(client, authorization):
    headers = {} if authorization is None else {"Authorization": authorization}
    response = client.get("/api/auth/me", headers=headers)
    assert response.status_code == 401
