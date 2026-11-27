"""Backup of the temporary mock prediction service."""

from app.validators import validate_review


PREDICTION_MODE = "MOCK"

_POSITIVE_WORDS = {
    "amazing", "excellent", "great", "good", "love", "loved",
    "wonderful", "best", "enjoyed", "fun", "brilliant", "fantastic",
}
_NEGATIVE_WORDS = {
    "awful", "bad", "boring", "hate", "hated", "poor", "terrible",
    "worst", "disappointing", "dull", "waste", "disliked",
}


class PredictionError(Exception):
    """Raised when a prediction cannot be generated or validated."""


def predict_review(review: str) -> tuple[str, float]:
    """Return a temporary mock prediction; retained only as a backup."""
    is_valid, message = validate_review(review)
    if not is_valid:
        raise PredictionError(message)

    words = set(review.lower().replace(",", " ").replace(".", " ").split())
    positive_score = len(words & _POSITIVE_WORDS)
    negative_score = len(words & _NEGATIVE_WORDS)

    if positive_score == negative_score:
        confidence = 0.60 if positive_score == 0 else 0.55
        return "Neutral", confidence

    score_difference = abs(positive_score - negative_score)
    confidence = min(0.95, 0.55 + score_difference * 0.10)
    if positive_score > negative_score:
        return "Positive", confidence
    return "Negative", confidence
