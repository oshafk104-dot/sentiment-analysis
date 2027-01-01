import pytest

from app.mock_prediction_service import predict_review as predict_mock
from app.prediction_service import (
    PREDICTION_MODE,
    PredictionError,
    predict_batch_reviews,
    predict_review,
)


def test_service_uses_the_real_model():
    assert PREDICTION_MODE == "REAL"


@pytest.mark.parametrize(
    ("review", "expected_sentiment"),
    [
        (
            "This movie is absolutely wonderful, brilliant and entertaining. "
            "The performances are excellent and the story is deeply moving.",
            "Positive",
        ),
        (
            "This movie is awful, boring, and terrible. The performances are "
            "painful, the story is dull, and I hated every minute.",
            "Negative",
        ),
        (
            "A man enters a room and sits at a table. He reads a letter, looks "
            "out the window, and leaves. Later, another person enters the same "
            "room and places a book on the table.",
            "Neutral",
        ),
    ],
)
def test_saved_model_predicts_each_supported_sentiment(review, expected_sentiment):
    prediction = predict_review(review)

    assert prediction["sentiment"] == expected_sentiment
    assert 0.0 <= prediction["score"] <= 1.0
    assert 0.0 <= prediction["confidence"] <= 1.0


def test_real_prediction_rejects_invalid_input():
    with pytest.raises(PredictionError, match="enter a movie review"):
        predict_review("   ")


def test_real_batch_prediction_preserves_order_and_values():
    reviews = [
        "This movie was absolutely fantastic and wonderful. I loved every moment of it.",
        "A man enters a room and sits at a table. He reads a letter, looks out the window, and leaves. Later, another person enters the same room and places a book on the table.",
        "This movie was terrible, boring and disappointing. I hated every minute of it.",
    ]

    results = predict_batch_reviews(reviews)

    assert [result["sentiment"] for result in results] == [
        "Positive",
        "Neutral",
        "Negative",
    ]
    assert all(set(result) == {"sentiment", "score", "confidence"} for result in results)


@pytest.mark.parametrize(
    ("reviews", "message"),
    [
        ([], "at least one review"),
        (["valid review", "!!!"], "Review 2"),
        (["x" * 5001], "Review 1"),
    ],
)
def test_real_batch_prediction_rejects_invalid_reviews(reviews, message):
    with pytest.raises(PredictionError, match=message):
        predict_batch_reviews(reviews)


@pytest.mark.parametrize(
    ("review", "expected_label"),
    [
        ("A brilliant, excellent, wonderful movie", "Positive"),
        ("A terrible, boring, awful movie", "Negative"),
        ("An ordinary movie with a plot", "Neutral"),
    ],
)
def test_mock_prediction_is_preserved_as_backup(review, expected_label):
    label, confidence = predict_mock(review)

    assert label == expected_label
    assert 0.0 <= confidence <= 1.0
