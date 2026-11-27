import re
from html import unescape


def clean_text(text: str) -> str:
    """
    Clean movie review text while preserving sentiment-related negations.
    """

    if not isinstance(text, str):
        raise ValueError("Input must be a string")

    if not text.strip():
        return ""

    # Convert HTML entities and lowercase
    text = unescape(text).lower()

    # Remove URLs
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Expand common contractions before removing punctuation
    contractions = {
        "isn't": "is not",
        "wasn't": "was not",
        "aren't": "are not",
        "weren't": "were not",
        "don't": "do not",
        "doesn't": "does not",
        "didn't": "did not",
        "can't": "cannot",
        "couldn't": "could not",
        "wouldn't": "would not",
        "shouldn't": "should not",
        "won't": "will not",
        "haven't": "have not",
        "hasn't": "has not",
        "hadn't": "had not",
        "mustn't": "must not",
        "i'm": "i am",
        "it's": "it is",
        "that's": "that is",
        "there's": "there is",
        "they're": "they are",
        "you're": "you are",
        "we're": "we are",
        "i've": "i have",
        "they've": "they have",
        "we've": "we have",
        "i'd": "i would",
        "i'll": "i will",
    }

    for contraction, expanded in contractions.items():
        text = re.sub(
            r"\b" + re.escape(contraction) + r"\b",
            expanded,
            text
        )

    # Keep alphabetic characters and whitespace
    text = re.sub(r"[^a-z\s]", " ", text)

    # Collapse multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text
