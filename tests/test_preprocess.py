import pytest
from src.preprocess import clean_text


def test_empty_string():
    assert clean_text("") == ""


def test_only_punctuation():
    assert clean_text("!!! ??? ...") == ""


def test_html_removal():
    assert clean_text("<b>Amazing</b> movie") == "amazing movie"


def test_emojis():
    assert clean_text("Amazing movie 😍🔥") == "amazing movie"


def test_negation_preservation():
    assert clean_text("This movie isn't good") == "this movie is not good"


def test_url_removal():
    assert clean_text("Great movie https://example.com") == "great movie"


def test_non_string_input():
    with pytest.raises(ValueError):
        clean_text(None)
