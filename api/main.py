"""HTTP API exposing the saved IMDb sentiment model."""

import os
from typing import cast

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.prediction_service import (
    PredictionError,
    get_trained_sentiments,
    predict_batch_reviews,
    predict_review,
)
from app.validators import validate_review
from api.schemas import (
    MAX_BATCH_REVIEWS,
    BatchPredictionRequest,
    BatchPredictionResponse,
    HealthResponse,
    PredictionResponse,
    ReviewRequest,
)
from api.schemas import SentimentLabel
from api.auth import get_current_user, get_optional_user
from api.database import get_db
from api.models import Analysis, Batch, User
from api.schemas import (
    AnalysisResponse,
    BatchDetailResponse,
    BatchResponse,
    LoginRequest,
    LogoutResponse,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from api.security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    hash_password,
    verify_password,
)


def _local_origins() -> list[str]:
    """Return configured browser origins, defaulting to local Vite dev servers."""
    configured = os.getenv("SENTIMENTAI_CORS_ORIGINS")
    if configured:
        return [origin.strip() for origin in configured.split(",") if origin.strip()]
    return [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


app = FastAPI(
    title="SentimentAI API",
    description=(
        "Movie-review sentiment predictions from the existing Logistic Regression "
        "and TF-IDF model. Neutral is threshold-derived, not a trained class."
    ),
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_local_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)


def _validate_review(review: str, *, index: int | None = None) -> None:
    valid, message = validate_review(review)
    if not valid:
        detail = f"Review {index}: {message}" if index is not None else message
        raise HTTPException(status_code=422, detail=detail)


def _prediction_unavailable(exc: PredictionError) -> HTTPException:
    return HTTPException(
        status_code=503,
        detail=f"The sentiment model could not complete the prediction: {exc}",
    )


def _prediction_response(result: dict[str, str | float]) -> PredictionResponse:
    """Serialize adapter output using the lowercase labels returned by src.predict."""
    return PredictionResponse(
        sentiment=cast(SentimentLabel, str(result["sentiment"]).lower()),
        score=float(result["score"]),
        confidence=float(result["confidence"]),
    )


def _save_analysis(
    db: Session,
    user: User,
    review: str,
    prediction: PredictionResponse,
    *,
    batch_id: int | None = None,
) -> Analysis:
    analysis = Analysis(
        user_id=user.id,
        batch_id=batch_id,
        review_text=review,
        sentiment=prediction.sentiment,
        confidence=prediction.confidence,
        positive_score=prediction.score,
        negative_score=1.0 - prediction.score,
    )
    db.add(analysis)
    return analysis


def _commit_history(db: Session) -> None:
    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise


@app.get("/api/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    """Check that the API and saved model artifacts are available."""
    try:
        get_trained_sentiments()
    except PredictionError as exc:
        raise _prediction_unavailable(exc) from exc
    return HealthResponse(status="ok", model="ready")


@app.post(
    "/api/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["authentication"],
)
def register(request: RegisterRequest, db: Session = Depends(get_db)) -> User:
    """Create an account after validating and hashing credentials."""
    email = str(request.email).lower()
    if db.scalar(select(User).where(User.email == email)) is not None:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    user = User(name=request.name, email=email, hashed_password=hash_password(request.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists.",
        ) from exc
    db.refresh(user)
    return user


@app.post("/api/auth/login", response_model=TokenResponse, tags=["authentication"])
def login(request: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Verify credentials and issue a signed, expiring access token."""
    email = str(request.email).lower()
    user = db.scalar(select(User).where(User.email == email))
    if user is None or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        token = create_access_token(user.id)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return TokenResponse(
        access_token=token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@app.get("/api/auth/me", response_model=UserResponse, tags=["authentication"])
def auth_me(current_user: User = Depends(get_current_user)) -> User:
    """Return the verified account without exposing password fields."""
    return current_user


@app.post("/api/auth/logout", response_model=LogoutResponse, tags=["authentication"])
def logout(current_user: User = Depends(get_current_user)) -> LogoutResponse:
    """Explain client-side logout for the stateless bearer-token scheme."""
    return LogoutResponse(message="Logged out. Discard the access token on this device.")


@app.post("/api/predict", response_model=PredictionResponse, tags=["predictions"])
def predict(
    request: ReviewRequest,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> PredictionResponse:
    """Classify one review using the existing prediction adapter."""
    _validate_review(request.text)
    try:
        response = _prediction_response(predict_review(request.text))
    except PredictionError as exc:
        raise _prediction_unavailable(exc) from exc
    if current_user is not None:
        try:
            _save_analysis(db, current_user, request.text, response)
            _commit_history(db)
        except SQLAlchemyError as exc:
            raise HTTPException(status_code=503, detail="Prediction history could not be saved.") from exc
    return response


@app.post(
    "/api/predict/batch",
    response_model=BatchPredictionResponse,
    tags=["predictions"],
)
def predict_batch(
    request: BatchPredictionRequest,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> BatchPredictionResponse:
    """Classify up to the existing 20-review batch limit in input order."""
    if len(request.texts) > MAX_BATCH_REVIEWS:
        # The schema also enforces this limit; retain an explicit guard here so
        # the route's behavior remains clear if its request model changes.
        raise HTTPException(
            status_code=422,
            detail=f"Please limit a batch to {MAX_BATCH_REVIEWS} reviews.",
        )
    for index, review in enumerate(request.texts, start=1):
        _validate_review(review, index=index)

    try:
        predictions = predict_batch_reviews(request.texts)
    except PredictionError as exc:
        raise _prediction_unavailable(exc) from exc
    response = BatchPredictionResponse(
        results=[_prediction_response(result) for result in predictions]
    )
    if current_user is not None:
        try:
            labels = [result.sentiment for result in response.results]
            batch = Batch(
                user_id=current_user.id,
                total_reviews=len(response.results),
                positive_count=labels.count("positive"),
                negative_count=labels.count("negative"),
                neutral_count=labels.count("neutral"),
            )
            db.add(batch)
            db.flush()
            for review, result in zip(request.texts, response.results):
                _save_analysis(db, current_user, review, result, batch_id=batch.id)
            _commit_history(db)
        except SQLAlchemyError as exc:
            db.rollback()
            raise HTTPException(status_code=503, detail="Batch history could not be saved.") from exc
    return response


@app.get("/api/history", response_model=list[AnalysisResponse], tags=["history"])
def get_history(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[Analysis]:
    return list(
        db.scalars(
            select(Analysis)
            .where(Analysis.user_id == current_user.id)
            .order_by(Analysis.created_at.desc(), Analysis.id.desc())
        )
    )


@app.get("/api/history/{analysis_id}", response_model=AnalysisResponse, tags=["history"])
def get_history_item(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Analysis:
    analysis = db.scalar(
        select(Analysis).where(
            Analysis.id == analysis_id, Analysis.user_id == current_user.id
        )
    )
    if analysis is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return analysis


@app.delete("/api/history/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["history"])
def delete_history_item(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    result = db.execute(
        delete(Analysis).where(
            Analysis.id == analysis_id, Analysis.user_id == current_user.id
        )
    )
    if result.rowcount == 0:
        db.rollback()
        raise HTTPException(status_code=404, detail="Analysis not found.")
    db.commit()


@app.delete("/api/history", status_code=status.HTTP_204_NO_CONTENT, tags=["history"])
def clear_history(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> None:
    db.execute(delete(Analysis).where(Analysis.user_id == current_user.id))
    db.execute(delete(Batch).where(Batch.user_id == current_user.id))
    db.commit()


@app.get("/api/batches", response_model=list[BatchResponse], tags=["batches"])
def get_batches(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[Batch]:
    return list(
        db.scalars(
            select(Batch)
            .where(Batch.user_id == current_user.id)
            .order_by(Batch.created_at.desc(), Batch.id.desc())
        )
    )


@app.get("/api/batches/{batch_id}", response_model=BatchDetailResponse, tags=["batches"])
def get_batch(
    batch_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BatchDetailResponse:
    batch = db.scalar(
        select(Batch).where(Batch.id == batch_id, Batch.user_id == current_user.id)
    )
    if batch is None:
        raise HTTPException(status_code=404, detail="Batch not found.")
    results = list(
        db.scalars(
            select(Analysis)
            .where(Analysis.batch_id == batch.id, Analysis.user_id == current_user.id)
            .order_by(Analysis.id)
        )
    )
    return BatchDetailResponse(
        id=batch.id,
        total_reviews=batch.total_reviews,
        positive_count=batch.positive_count,
        negative_count=batch.negative_count,
        neutral_count=batch.neutral_count,
        created_at=batch.created_at,
        results=results,
    )
