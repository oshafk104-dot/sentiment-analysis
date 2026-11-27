from app.validators import MAX_REVIEW_LENGTH, validate_review


def test_empty_review_is_rejected():
    is_valid, message = validate_review("   ")
    assert not is_valid
    assert "enter" in message.lower()


def test_review_over_limit_is_rejected():
    is_valid, message = validate_review("a" * (MAX_REVIEW_LENGTH + 1))
    assert not is_valid
    assert "too long" in message.lower()


def test_valid_review_is_accepted():
    is_valid, message = validate_review("This was a great movie!")
    assert is_valid
    assert message == ""


def test_review_at_maximum_length_is_accepted():
    is_valid, message = validate_review("a" * MAX_REVIEW_LENGTH)
    assert is_valid
    assert message == ""


def test_review_without_preprocessable_words_is_rejected():
    is_valid, message = validate_review("!!! 😊")
    assert not is_valid
    assert "readable words" in message.lower()


def test_non_string_review_is_rejected():
    is_valid, message = validate_review(None)
    assert not is_valid
    assert message
