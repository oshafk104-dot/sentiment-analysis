from pathlib import Path

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from src.preprocess import clean_text


# File paths
DATA_PATH = Path("data/raw/IMDB Dataset.csv")
MODEL_DIR = Path("models")
PROCESSED_DIR = Path("data/processed")

RANDOM_STATE = 42


def train_model():

    print("Loading IMDb dataset...")

    df = pd.read_csv(DATA_PATH)

    # Normalize sentiment labels
    df["sentiment"] = df["sentiment"].str.strip().str.lower()

    # Check labels
    valid_labels = {"positive", "negative"}
    if not set(df["sentiment"].unique()).issubset(valid_labels):
        raise ValueError("Unexpected sentiment labels found")

    # Remove reviews having conflicting sentiment labels
    conflicting = (
        df.groupby("review")["sentiment"].transform("nunique") > 1
    )
    conflicting_count = int(conflicting.sum())
    df = df.loc[~conflicting].copy()

    # Remove exact duplicate reviews before splitting
    before_deduplication = len(df)
    df = df.drop_duplicates(subset="review", keep="first")
    duplicates_removed = before_deduplication - len(df)

    print(f"Conflicting-label rows removed: {conflicting_count}")
    print(f"Duplicate reviews removed: {duplicates_removed}")
    print(f"Remaining reviews: {len(df)}")

    X = df["review"]
    y = df["sentiment"]

    # Stratified 80/20 split
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=y
    )

    print(f"Training reviews: {len(X_train)}")
    print(f"Testing reviews: {len(X_test)}")

    # Apply the same preprocessing function
    print("Cleaning reviews...")

    X_train_clean = X_train.map(clean_text)
    X_test_clean = X_test.map(clean_text)

    if not any(text.strip() for text in X_train_clean):
        raise ValueError("All training reviews became empty after cleaning")

    # TF-IDF: fit ONLY on training data
    print("Creating TF-IDF features...")

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=50000,
        min_df=2
    )

    X_train_tfidf = vectorizer.fit_transform(X_train_clean)
    X_test_tfidf = vectorizer.transform(X_test_clean)

    print(f"TF-IDF features: {len(vectorizer.get_feature_names_out())}")

    # Logistic Regression
    print("Training Logistic Regression...")

    model = LogisticRegression(
        max_iter=1000,
        random_state=RANDOM_STATE
    )

    model.fit(X_train_tfidf, y_train)

    # Save model artifacts
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(
        vectorizer,
        MODEL_DIR / "tfidf_vectorizer.joblib"
    )

    joblib.dump(
        model,
        MODEL_DIR / "logistic_regression.joblib"
    )

    # Save held-out raw test data for evaluation
    test_df = pd.DataFrame({
        "review": X_test,
        "sentiment": y_test
    })

    test_df.to_csv(
        PROCESSED_DIR / "test.csv",
        index=False
    )

    print("\nMODEL TRAINING COMPLETED!")
    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}")
    print("Saved vectorizer: models/tfidf_vectorizer.joblib")
    print("Saved model: models/logistic_regression.joblib")
    print("Saved test data: data/processed/test.csv")


if __name__ == "__main__":
    train_model()
