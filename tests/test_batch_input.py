import pytest

from app.batch_input import parse_csv_reviews, parse_delimited_reviews


def test_delimiter_parsing_preserves_multiline_reviews():
    reviews = parse_delimited_reviews(
        "First line of review one.\nSecond line.\n---\nReview two."
    )

    assert reviews == ["First line of review one.\nSecond line.", "Review two."]


def test_csv_parsing_reads_review_column_case_insensitively():
    reviews = parse_csv_reviews(
        b"Review,sentiment\n\"A film, with a comma\",positive\nA second film,negative\n"
    )

    assert reviews == ["A film, with a comma", "A second film"]


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (b"sentiment\npositive\n", "review.*column"),
        (b"review\n\n", "does not contain any reviews"),
        (b"\xff", "UTF-8"),
    ],
)
def test_csv_parsing_rejects_invalid_files(content, message):
    with pytest.raises(ValueError, match=message):
        parse_csv_reviews(content)
