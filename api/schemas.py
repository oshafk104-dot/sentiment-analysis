"""Request and response models for the SentimentAI HTTP API."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


MAX_BATCH_REVIEWS = 20
SentimentLabel = Literal["positive", "negative", "neutral"]


class APIModel(BaseModel):
    """Reject misspelled or unexpected fields at the API boundary."""

    model_config = ConfigDict(extra="forbid", from_attributes=True)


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


class RegisterRequest(APIModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name must contain at least one non-space character.")
        return value


class LoginRequest(APIModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(APIModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime


class TokenResponse(APIModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int


class LogoutResponse(APIModel):
    message: str


class AnalysisResponse(APIModel):
    id: int
    batch_id: int | None
    review_text: str
    sentiment: SentimentLabel
    confidence: float
    positive_score: float
    negative_score: float
    created_at: datetime


class BatchResponse(APIModel):
    id: int
    total_reviews: int
    positive_count: int
    negative_count: int
    neutral_count: int
    created_at: datetime


class BatchDetailResponse(BatchResponse):
    results: list[AnalysisResponse]
