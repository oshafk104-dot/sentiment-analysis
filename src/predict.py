"""Prediction helpers for the saved binary sentiment model.

Neutral is a threshold-derived label, not a class trained by the model. Its
confidence is a threshold-based measure of distance from the positive/negative
decision boundaries, not a model probability for a neutral class.
"""

from pathlib import Path
from typing import TypedDict

import joblib

from src.preprocess import clean_text


class Prediction(TypedDict):
    """One sentiment result and its associated confidence values."""

    sentiment: str
    score: float
    confidence: float


_ROOT = Path(__file__).resolve().parent.parent
_MODEL = joblib.load(_ROOT / "models" / "logistic_regression.joblib")
_VECTORIZER = joblib.load(_ROOT / "models" / "tfidf_vectorizer.joblib")


def predict(text: str) -> Prediction:
    """Classify text using positive probability thresholds.

    Raises:
        ValueError: If text is not a non-empty string or cleaning removes it.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Input must be a non-empty string")

    cleaned = clean_text(text)
    if not cleaned:
        raise ValueError("Input contains no text after cleaning")

    features = _VECTORIZER.transform([cleaned])
    probabilities = _MODEL.predict_proba(features)[0]
    classes = list(_MODEL.classes_)
    try:
        positive_probability = float(probabilities[classes.index("positive")])
        negative_probability = float(probabilities[classes.index("negative")])
    except ValueError as exc:
        raise RuntimeError("Saved model must contain positive and negative classes") from exc

    if positive_probability > 0.60:
        sentiment = "positive"
        confidence = positive_probability
    elif positive_probability < 0.40:
        sentiment = "negative"
        confidence = negative_probability
    else:
        sentiment = "neutral"
        # Threshold-based confidence only; the binary model has no neutral probability.
        confidence = 1.0 - abs(positive_probability - 0.5) * 2.0

    return {
        "sentiment": sentiment,
        "score": positive_probability,
        "confidence": confidence,
    }


def predict_batch(texts: list[str]) -> list[Prediction]:
    """Return one prediction per input text, preserving input order."""
    if isinstance(texts, (str, bytes)) or not isinstance(texts, list):
        raise ValueError("texts must be a list of strings")
    return [predict(text) for text in texts]
