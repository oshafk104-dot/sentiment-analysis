import csv
from io import StringIO
import re


def parse_delimited_reviews(text: str) -> list[str]:
    return [
        review.strip()
        for review in re.split(r"(?m)^\s*---\s*$", text)
        if review.strip()
    ]


def parse_csv_reviews(content: bytes) -> list[str]:
    try:
        decoded = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("CSV file must use UTF-8 encoding.") from exc

    reader = csv.DictReader(StringIO(decoded))
    if not reader.fieldnames or "review" not in {
        field.strip().casefold() for field in reader.fieldnames
    }:
        raise ValueError("CSV file must include a 'review' column.")

    review_column = next(
        field for field in reader.fieldnames if field.strip().casefold() == "review"
    )
    reviews = [
        (row.get(review_column) or "").strip()
        for row in reader
        if (row.get(review_column) or "").strip()
    ]
    if not reviews:
        raise ValueError("CSV file does not contain any reviews.")
    return reviews
