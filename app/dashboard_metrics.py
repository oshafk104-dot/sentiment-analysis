"""Read dashboard summary values from the project's saved reports and model."""

from pathlib import Path
import re

from app.prediction_service import (
    PredictionError,
    get_supported_sentiments,
    get_trained_sentiments,
)


ROOT_DIR = Path(__file__).resolve().parent.parent


def _report_value(report_path: Path, pattern: str, cast: type[int] | type[float]):
    try:
        report_text = report_path.read_text(encoding="utf-8")
    except OSError:
        return None

    match = re.search(pattern, report_text, re.MULTILINE | re.IGNORECASE)
    if not match:
        return None
    try:
        return cast(match.group(1))
    except ValueError:
        return None


def load_dashboard_metrics() -> list[tuple[str, str, str]]:
    """Build dashboard cards from saved reports and the current model labels."""
    accuracy = _report_value(
        ROOT_DIR / "reports" / "evaluation_report.md",
        r"^- Accuracy:\s*([0-9]+(?:\.[0-9]+)?)",
        float,
    )
    review_count = _report_value(
        ROOT_DIR / "reports" / "dataset_summary.md",
        r"^- Total rows:\s*(\d+)",
        int,
    )

    supported_sentiments = get_supported_sentiments()
    try:
        trained_sentiments = get_trained_sentiments()
        derived_sentiments = tuple(
            label
            for label in supported_sentiments
            if label.casefold() not in {trained.casefold() for trained in trained_sentiments}
        )
        sentiment_note = (
            f"{len(trained_sentiments)} model classes; "
            f"{', '.join(derived_sentiments) or 'no derived labels'} "
            "threshold-derived"
        )
    except PredictionError:
        sentiment_note = "Labels supported by the app's prediction adapter"

    return [
        (
            "Evaluation accuracy",
            f"{accuracy:.2%}" if accuracy is not None else "Unavailable",
            "Held-out IMDb evaluation report",
        ),
        (
            "Reviews in dataset",
            f"{review_count:,}" if review_count is not None else "Unavailable",
            "IMDb dataset summary report",
        ),
        (
            "Sentiments shown",
            str(len(supported_sentiments)),
            sentiment_note,
        ),
    ]
