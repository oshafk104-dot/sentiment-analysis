"""HTTP API exposing the saved IMDb sentiment model."""

import os
from typing import cast

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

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
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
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


@app.get("/api/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    """Check that the API and saved model artifacts are available."""
    try:
        get_trained_sentiments()
    except PredictionError as exc:
        raise _prediction_unavailable(exc) from exc
    return HealthResponse(status="ok", model="ready")


@app.post("/api/predict", response_model=PredictionResponse, tags=["predictions"])
def predict(request: ReviewRequest) -> PredictionResponse:
    """Classify one review using the existing prediction adapter."""
    _validate_review(request.text)
    try:
        return _prediction_response(predict_review(request.text))
    except PredictionError as exc:
        raise _prediction_unavailable(exc) from exc


@app.post(
    "/api/predict/batch",
    response_model=BatchPredictionResponse,
    tags=["predictions"],
)
def predict_batch(request: BatchPredictionRequest) -> BatchPredictionResponse:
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
    return BatchPredictionResponse(
        results=[_prediction_response(result) for result in predictions]
    )
