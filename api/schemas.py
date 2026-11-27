"""Request and response models for the SentimentAI HTTP API."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


MAX_BATCH_REVIEWS = 20
SentimentLabel = Literal["positive", "negative", "neutral"]


class APIModel(BaseModel):
    """Reject misspelled or unexpected fields at the API boundary."""

    model_config = ConfigDict(extra="forbid")


class ReviewRequest(APIModel):
    text: str = Field(description="Raw movie review text to classify.")


class BatchPredictionRequest(APIModel):
    texts: list[str] = Field(
        min_length=1,
        max_length=MAX_BATCH_REVIEWS,
        description=f"Between 1 and {MAX_BATCH_REVIEWS} movie reviews, in input order.",
    )


class PredictionResponse(APIModel):
    sentiment: SentimentLabel
    score: float = Field(ge=0.0, le=1.0, description="Positive-class probability.")
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description=(
            "Prediction confidence from the existing model adapter. For neutral, "
            "this is threshold-derived and is not a neutral-class probability."
        ),
    )


class BatchPredictionResponse(APIModel):
    results: list[PredictionResponse]


class HealthResponse(APIModel):
    status: Literal["ok"]
    model: Literal["ready"]
