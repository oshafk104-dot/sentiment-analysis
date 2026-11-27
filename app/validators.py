from src.preprocess import clean_text


MAX_REVIEW_LENGTH = 5000


def validate_review(review: str) -> tuple[bool, str]:
    """Validate raw and preprocessed review text before prediction."""
    if not isinstance(review, str):
        return False, "Please enter a movie review."

    if not review.strip():
        return False, "Please enter a movie review before predicting."

    if len(review) > MAX_REVIEW_LENGTH:
        return (
            False,
            f"Review is too long. Please use no more than {MAX_REVIEW_LENGTH:,} characters.",
        )

    if not clean_text(review):
        return False, "Please include some readable words in your review."

    return True, ""
