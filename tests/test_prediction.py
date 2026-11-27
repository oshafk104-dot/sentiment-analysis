import numpy as np
import pytest

from src import predict as prediction_module
from src.predict import predict, predict_batch


def test_positive_review():
    result = predict("A wonderful, moving film with excellent performances.")
    assert result["sentiment"] == "positive"
    assert result["score"] > 0.60
    assert result["confidence"] == result["score"]


def test_negative_review():
    result = predict("A terrible, boring film with awful performances.")
    assert result["sentiment"] == "negative"
    assert result["score"] < 0.40
    assert result["confidence"] == pytest.approx(1.0 - result["score"])


@pytest.mark.parametrize("probability", [0.40, 0.50, 0.60])
def test_neutral_threshold_handling(monkeypatch, probability):
    class Vectorizer:
        def transform(self, texts):
            return texts

    class Model:
        classes_ = np.array(["negative", "positive"])

        def predict_proba(self, features):
            return np.array([[1.0 - probability, probability]])

    monkeypatch.setattr(prediction_module, "_VECTORIZER", Vectorizer())
    monkeypatch.setattr(prediction_module, "_MODEL", Model())

    result = predict("An adequately descriptive review.")
    assert result["sentiment"] == "neutral"
    assert result["score"] == pytest.approx(probability)
    assert result["confidence"] == pytest.approx(
        1.0 - abs(probability - 0.5) * 2.0
    )


@pytest.mark.parametrize("text", ["", "   ", "!!! ???"])
def test_empty_or_cleaned_empty_input(text):
    with pytest.raises(ValueError):
        predict(text)


@pytest.mark.parametrize("text", [None, 42, ["review"]])
def test_non_string_input(text):
    with pytest.raises(ValueError):
        predict(text)


def test_batch_prediction():
    results = predict_batch([
        "A wonderful and excellent movie.",
        "A terrible and awful movie.",
    ])
    assert len(results) == 2
    assert results[0]["sentiment"] == "positive"
    assert results[1]["sentiment"] == "negative"
    assert all(set(result) == {"sentiment", "score", "confidence"} for result in results)
