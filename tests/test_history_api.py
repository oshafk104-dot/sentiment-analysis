import pytest
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.database import Base, get_db
from api.main import app
from api.models import Analysis, Batch


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "test-only-signing-secret-with-32-chars")
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client, testing_session
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()


def create_user(client, email):
    created = client.post(
        "/api/auth/register",
        json={"name": email.split("@")[0], "email": email, "password": "safe-password-123"},
    )
    assert created.status_code == 201
    login = client.post(
        "/api/auth/login", json={"email": email, "password": "safe-password-123"}
    )
    assert login.status_code == 200
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_anonymous_predictions_keep_response_and_are_not_saved(client, monkeypatch):
    test_client, testing_session = client
    monkeypatch.setattr(
        "api.main.predict_review",
        lambda review: {"sentiment": "Positive", "score": 0.8, "confidence": 0.8},
    )
    monkeypatch.setattr(
        "api.main.predict_batch_reviews",
        lambda reviews: [
            {"sentiment": "Positive", "score": 0.8, "confidence": 0.8}
            for _ in reviews
        ],
    )

    single = test_client.post("/api/predict", json={"text": "A good film."})
    batch = test_client.post(
        "/api/predict/batch", json={"texts": ["A good film.", "A nice film."]}
    )
    assert single.status_code == 200
    assert set(single.json()) == {"sentiment", "score", "confidence"}
    assert batch.status_code == 200
    assert set(batch.json()) == {"results"}
    assert all(set(item) == {"sentiment", "score", "confidence"} for item in batch.json()["results"])
    invalid_token = test_client.post(
        "/api/predict",
        json={"text": "A good film."},
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert invalid_token.status_code == 401

    headers = create_user(test_client, "anon@example.com")
    assert test_client.get("/api/history", headers=headers).json() == []
    with testing_session() as db:
        assert db.scalar(select(func.count()).select_from(Analysis)) == 0
        assert db.scalar(select(func.count()).select_from(Batch)) == 0


def test_authenticated_single_and_batch_predictions_are_saved(client, monkeypatch):
    test_client, _ = client
    headers = create_user(test_client, "owner@example.com")
    monkeypatch.setattr(
        "api.main.predict_review",
        lambda review: {"sentiment": "positive", "score": 0.82, "confidence": 0.82},
    )
    monkeypatch.setattr(
        "api.main.predict_batch_reviews",
        lambda reviews: [
            {"sentiment": sentiment, "score": score, "confidence": confidence}
            for sentiment, score, confidence in [
                ("positive", 0.85, 0.85),
                ("negative", 0.2, 0.8),
                ("neutral", 0.5, 1.0),
            ][: len(reviews)]
        ],
    )

    single = test_client.post(
        "/api/predict", json={"text": "A memorable film."}, headers=headers
    )
    batch = test_client.post(
        "/api/predict/batch",
        json={"texts": ["Great!", "Awful!", "Average!"]},
        headers=headers,
    )
    assert single.json() == {"sentiment": "positive", "score": 0.82, "confidence": 0.82}
    assert [item["sentiment"] for item in batch.json()["results"]] == [
        "positive",
        "negative",
        "neutral",
    ]

    history = test_client.get("/api/history", headers=headers)
    assert history.status_code == 200
    assert len(history.json()) == 4
    standalone = next(row for row in history.json() if row["batch_id"] is None)
    assert standalone["review_text"] == "A memorable film."
    assert standalone["positive_score"] == pytest.approx(0.82)
    assert standalone["negative_score"] == pytest.approx(0.18)

    batches = test_client.get("/api/batches", headers=headers)
    assert batches.status_code == 200
    assert len(batches.json()) == 1
    assert batches.json()[0]["total_reviews"] == 3
    assert batches.json()[0]["positive_count"] == 1
    assert batches.json()[0]["negative_count"] == 1
    assert batches.json()[0]["neutral_count"] == 1
    detail = test_client.get(f"/api/batches/{batches.json()[0]['id']}", headers=headers)
    assert detail.status_code == 200
    assert len(detail.json()["results"]) == 3
    deleted = test_client.delete(f"/api/history/{standalone['id']}", headers=headers)
    assert deleted.status_code == 204
    assert len(test_client.get("/api/history", headers=headers).json()) == 3


def test_two_users_cannot_read_or_delete_each_others_records(client, monkeypatch):
    test_client, _ = client
    headers_a = create_user(test_client, "user-a@example.com")
    headers_b = create_user(test_client, "user-b@example.com")
    monkeypatch.setattr(
        "api.main.predict_review",
        lambda review: {"sentiment": "positive", "score": 0.9, "confidence": 0.9},
    )
    monkeypatch.setattr(
        "api.main.predict_batch_reviews",
        lambda reviews: [
            {"sentiment": "positive", "score": 0.9, "confidence": 0.9}
            for _ in reviews
        ],
    )
    test_client.post("/api/predict", json={"text": "Private review"}, headers=headers_a)
    test_client.post(
        "/api/predict/batch", json={"texts": ["Private batch review"]}, headers=headers_a
    )
    analysis = test_client.get("/api/history", headers=headers_a).json()[0]
    batch = test_client.get("/api/batches", headers=headers_a).json()[0]

    assert len(test_client.get("/api/history", headers=headers_a).json()) == 2
    assert test_client.get("/api/history", headers=headers_b).json() == []
    assert test_client.get(f"/api/history/{analysis['id']}", headers=headers_b).status_code == 404
    assert test_client.delete(f"/api/history/{analysis['id']}", headers=headers_b).status_code == 404
    assert test_client.get(f"/api/batches/{batch['id']}", headers=headers_b).status_code == 404
    assert test_client.get("/api/batches", headers=headers_b).json() == []

    assert test_client.delete("/api/history", headers=headers_b).status_code == 204
    assert len(test_client.get("/api/history", headers=headers_a).json()) == 2
    assert len(test_client.get("/api/batches", headers=headers_a).json()) == 1


def test_private_history_routes_reject_requests_without_token(client):
    test_client, _ = client
    for method, path in [
        ("get", "/api/history"),
        ("get", "/api/history/1"),
        ("delete", "/api/history"),
        ("delete", "/api/history/1"),
        ("get", "/api/batches"),
        ("get", "/api/batches/1"),
    ]:
        assert getattr(test_client, method)(path).status_code == 401


def test_saved_history_is_available_from_a_new_database_session():
    with TemporaryDirectory(prefix="sentimentai-test-", dir=Path(__file__).parent) as temp_dir:
        database_file = Path(temp_dir) / "restart-check.sqlite3"
        engine = create_engine(f"sqlite:///{database_file}")
        Base.metadata.create_all(engine)
        testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

        with testing_session() as db:
            from api.models import User

            user = User(
                name="Persistence Check",
                email="persistence@example.com",
                hashed_password="test-hash-only",
            )
            db.add(user)
            db.flush()
            db.add(
                Analysis(
                    user_id=user.id,
                    review_text="Kept between sessions",
                    sentiment="positive",
                    confidence=0.9,
                    positive_score=0.9,
                    negative_score=0.1,
                )
            )
            db.commit()

        with testing_session() as reopened_db:
            row = reopened_db.scalar(select(Analysis).where(Analysis.user_id == 1))
            assert row is not None
            assert row.review_text == "Kept between sessions"

        Base.metadata.drop_all(engine)
        engine.dispose()
