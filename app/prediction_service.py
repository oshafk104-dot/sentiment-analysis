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
