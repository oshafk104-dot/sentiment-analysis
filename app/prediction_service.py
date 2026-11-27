"""Adapter between the app and the trained model prediction API."""

import math
from numbers import Real
from typing import TypedDict

from app.validators import validate_review


PREDICTION_MODE = "REAL"
_SENTIMENT_LABELS = {"positive": "Positive", "negative": "Negative", "neutral": "Neutral"}


class PredictionResult(TypedDict):
    sentiment: str
    score: float
    confidence: float


class PredictionError(Exception):
    """Raised when input or the model prediction cannot be used."""


def get_supported_sentiments() -> tuple[str, ...]:
    """Return the labels the app can display for model predictions."""
    return tuple(_SENTIMENT_LABELS.values())


def get_trained_sentiments() -> tuple[str, ...]:
    """Read the trained class labels from the saved prediction model."""
    try:
        from src.predict import _MODEL
    except (ImportError, OSError, RuntimeError) as exc:
        raise PredictionError("The trained model classes could not be loaded.") from exc

    classes = getattr(_MODEL, "classes_", None)
    if classes is None:
        raise PredictionError("The trained model does not expose its class labels.")
    return tuple(str(label).title() for label in classes)


def _normalize_result(result: object) -> PredictionResult:
    if not isinstance(result, dict):
        raise PredictionError("The prediction API returned an unexpected result.")

    sentiment = result.get("sentiment")
    if not isinstance(sentiment, str) or sentiment.lower() not in _SENTIMENT_LABELS:
        raise PredictionError("The prediction API returned an unsupported sentiment.")

    score = result.get("score")
    confidence = result.get("confidence")
    values = (score, confidence)
    if any(
        isinstance(value, bool)
        or not isinstance(value, Real)
        or not math.isfinite(value)
        or not 0.0 <= value <= 1.0
        for value in values
    ):
        raise PredictionError("The prediction API returned invalid score or confidence values.")

    return {
        "sentiment": _SENTIMENT_LABELS[sentiment.lower()],
        "score": float(score),
        "confidence": float(confidence),
    }


def predict_review(review: str) -> PredictionResult:
    """Validate input and return a normalized result from the real model."""
    is_valid, message = validate_review(review)
    if not is_valid:
        raise PredictionError(message)

    try:
        from src.predict import predict

        result = predict(review)
    except ValueError as exc:
        raise PredictionError(str(exc)) from exc
    except (ImportError, OSError, RuntimeError) as exc:
        raise PredictionError(
            "The trained model could not be loaded or could not make a prediction."
        ) from exc

    return _normalize_result(result)


def predict_batch_reviews(reviews: list[str]) -> list[PredictionResult]:
    """Validate and classify a batch using the real prediction API."""
    if not isinstance(reviews, list) or not reviews:
        raise PredictionError("Provide at least one review for batch analysis.")

    for index, review in enumerate(reviews, start=1):
        is_valid, message = validate_review(review)
        if not is_valid:
            raise PredictionError(f"Review {index}: {message}")

    try:
        from src.predict import predict_batch

        results = predict_batch(reviews)
    except ValueError as exc:
        raise PredictionError(str(exc)) from exc
    except (ImportError, OSError, RuntimeError) as exc:
        raise PredictionError(
            "The trained model could not be loaded or could not analyze this batch."
        ) from exc

    if not isinstance(results, list) or len(results) != len(reviews):
        raise PredictionError("The prediction API returned an incomplete batch result.")

    return [_normalize_result(result) for result in results]
