from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app" / "app.py"
POSITIVE_REVIEW = (
    "This movie was absolutely fantastic and wonderful. "
    "I loved every moment of it."
)


def test_review_analysis_and_history_controls():
    app = AppTest.from_file(str(APP_PATH)).run(timeout=30)
    assert not app.exception

    app.text_area(key="review_text").set_value(POSITIVE_REVIEW).run(timeout=30)
    app.button(key="analyze_sentiment").click().run(timeout=30)

    assert not app.exception
    result_markup = "\n".join(str(element.value) for element in app.markdown)
    assert "Positive" in result_markup
    assert len(app.session_state["analysis_history"]) == 1

    app.radio(key="active_page").set_value("Analysis History").run(timeout=30)
    assert not app.exception
    app.button(key="clear_history").click().run(timeout=30)

    assert not app.exception
    assert app.session_state["analysis_history"] == []


def test_neutral_sample_control_populates_review_input():
    app = AppTest.from_file(str(APP_PATH)).run(timeout=30)

    app.button(key="sample_neutral").click().run(timeout=30)
    app.button(key="analyze_sentiment").click().run(timeout=30)

    assert not app.exception
    assert app.session_state["analysis_result"]["sentiment"] == "Neutral"


def test_empty_review_does_not_call_prediction_or_add_history():
    app = AppTest.from_file(str(APP_PATH)).run(timeout=30)
    app.button(key="analyze_sentiment").click().run(timeout=30)

    assert not app.exception
    assert len(app.session_state["analysis_history"]) == 0
    assert any("enter a movie review" in str(error.value).lower() for error in app.error)


def test_dashboard_metrics_use_native_widgets_without_literal_html():
    app = AppTest.from_file(str(APP_PATH)).run(timeout=30)
    app.radio(key="active_page").set_value("Dashboard").run(timeout=30)

    metrics = {(metric.label, str(metric.value)) for metric in app.metric}
    page_markup = "\n".join(str(element.value) for element in app.markdown)
    page_captions = {str(caption.value) for caption in app.caption}

    assert not app.exception
    assert len(app.metric) == 4
    assert metrics == {
        ("Training reviews", "39,665"),
        ("After deduplication", "49,582"),
        ("Test reviews", "9,917"),
        ("Accuracy", "90.51%"),
    }
    assert '<div class="metric-card">' not in page_markup
    assert '<div class="metric-label">' not in page_markup
    assert '<div class="metric-value">' not in page_markup


def test_batch_page_runs_real_model_and_renders_results():
    app = AppTest.from_file(str(APP_PATH)).run(timeout=30)
    app.radio(key="active_page").set_value("Batch Analysis").run(timeout=30)
    app.text_area(key="batch_text").set_value(
        "A wonderful movie with excellent performances.\n"
        "---\n"
        "A terrible and boring movie with awful performances."
    ).run(timeout=30)

    app.button(key="analyze_batch").click().run(timeout=30)

    assert not app.exception
    assert [entry["sentiment"] for entry in app.session_state["batch_result"]] == [
        "Positive",
        "Negative",
    ]
    assert len(app.dataframe) == 1


def test_batch_page_accepts_review_csv():
    app = AppTest.from_file(str(APP_PATH)).run(timeout=30)
    app.radio(key="active_page").set_value("Batch Analysis").run(timeout=30)
    app.file_uploader(key="batch_file").upload(
        "reviews.csv",
        b"review,sentiment\nA wonderful movie with excellent performances.,positive\n",
    ).run(timeout=30)

    app.button(key="analyze_batch").click().run(timeout=30)

    assert not app.exception
    assert [entry["sentiment"] for entry in app.session_state["batch_result"]] == [
        "Positive"
    ]
