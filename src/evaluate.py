from pathlib import Path

import pandas as pd
import joblib
import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from src.preprocess import clean_text


# File paths
MODEL_PATH = Path("models/logistic_regression.joblib")
VECTORIZER_PATH = Path("models/tfidf_vectorizer.joblib")
TEST_PATH = Path("data/processed/test.csv")

REPORT_PATH = Path("reports/evaluation_report.md")
MATRIX_PATH = Path("reports/confusion_matrix.png")

LABELS = ["negative", "positive"]


def explain_misclassification(review: str) -> str:
    """Give a cautious, rule-based guess about the error."""

    text = review.lower()

    if any(word in text.split() for word in ["but", "although", "however"]):
        return "Contrasting opinions may have created mixed sentiment."

    if any(word in text.split() for word in ["not", "never", "no"]):
        return "Negation or surrounding context may have confused the model."

    if len(text.split()) < 30:
        return "The short review may not provide enough sentiment context."

    return "Subtle wording, sarcasm, or context may have confused the model."


def evaluate_model():

    print("Loading saved model and test data...")

    if not all(path.exists() for path in [
        MODEL_PATH, VECTORIZER_PATH, TEST_PATH
    ]):
        raise FileNotFoundError("Model artifacts or test.csv are missing.")

    model = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)

    test_df = pd.read_csv(TEST_PATH)

    X_test = test_df["review"].fillna("").astype(str)
    y_test = test_df["sentiment"].astype(str)

    print("Cleaning test reviews...")

    X_test_clean = X_test.map(clean_text)

    print("Generating predictions...")

    X_test_tfidf = vectorizer.transform(X_test_clean)
    predictions = model.predict(X_test_tfidf)

    # Calculate evaluation metrics
    accuracy = accuracy_score(y_test, predictions)

    report_dict = classification_report(
        y_test,
        predictions,
        labels=LABELS,
        output_dict=True,
        zero_division=0
    )

    cm = confusion_matrix(
        y_test,
        predictions,
        labels=LABELS
    )

    # Save confusion matrix PNG
    MATRIX_PATH.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(6, 5))

    ax.imshow(cm, cmap="Blues")

    ax.set_title("IMDb Sentiment Confusion Matrix")
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("Actual Label")

    ax.set_xticks(range(len(LABELS)))
    ax.set_yticks(range(len(LABELS)))
    ax.set_xticklabels(LABELS)
    ax.set_yticklabels(LABELS)

    for i in range(len(LABELS)):
        for j in range(len(LABELS)):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center")

    fig.tight_layout()
    fig.savefig(MATRIX_PATH, dpi=150)
    plt.close(fig)

    # Find misclassified reviews
    errors = test_df.copy()
    errors["predicted"] = predictions

    errors = errors[
        errors["sentiment"] != errors["predicted"]
    ].head(5)

    # Generate Markdown report
    lines = [
        "# IMDb Sentiment Model Evaluation",
        "",
        "## 1. Overall Accuracy",
        f"- Accuracy: {accuracy:.4f} ({accuracy * 100:.2f}%)",
        "",
        "## 2. Classification Report",
        "",
        "| Class | Precision | Recall | F1-score | Support |",
        "|---|---:|---:|---:|---:|"
    ]

    for label in LABELS:
        metrics = report_dict[label]

        lines.append(
            f"| {label} | "
            f"{metrics['precision']:.4f} | "
            f"{metrics['recall']:.4f} | "
            f"{metrics['f1-score']:.4f} | "
            f"{int(metrics['support'])} |"
        )

    macro = report_dict["macro avg"]

    lines.extend([
        "",
        "## 3. Macro Average",
        f"- Precision: {macro['precision']:.4f}",
        f"- Recall: {macro['recall']:.4f}",
        f"- F1-score: {macro['f1-score']:.4f}",
        "",
        "## 4. Confusion Matrix",
        "",
        "| Actual / Predicted | Negative | Positive |",
        "|---|---:|---:|",
        f"| Negative | {cm[0, 0]} | {cm[0, 1]} |",
        f"| Positive | {cm[1, 0]} | {cm[1, 1]} |",
        "",
        f"Confusion matrix image: `{MATRIX_PATH}`",
        "",
        "## 5. Five Misclassified Examples"
    ])

    if errors.empty:
        lines.append("No misclassified reviews found.")
    else:
        for index, row in enumerate(errors.itertuples(), start=1):
            review = str(row.review).replace("\n", " ")
            review = review[:250]

            reason = explain_misclassification(str(row.review))

            lines.extend([
                "",
                f"### Example {index}",
                f"- Actual: {row.sentiment}",
                f"- Predicted: {row.predicted}",
                f"- Review: {review}...",
                f"- Possible reason: {reason}"
            ])

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    REPORT_PATH.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print("\nEVALUATION COMPLETED!")
    print(f"Accuracy: {accuracy * 100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        labels=LABELS,
        zero_division=0
    ))

    print("Confusion Matrix:")
    print(cm)

    print(f"\nReport saved: {REPORT_PATH}")
    print(f"Matrix saved: {MATRIX_PATH}")


if __name__ == "__main__":
    evaluate_model()
