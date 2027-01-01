from datetime import datetime
import csv
from html import escape
from io import StringIO
from pathlib import Path
import sys


ROOT_DIR = Path(__file__).resolve().parent.parent
if not sys.path or sys.path[0] != str(ROOT_DIR):
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from app.batch_input import parse_csv_reviews, parse_delimited_reviews
from app.components import (
    inject_global_styles,
    render_metric_cards,
    render_model_info,
    render_sentiment_result,
)
from app.prediction_service import (
    PREDICTION_MODE,
    PredictionError,
    predict_batch_reviews,
    predict_review,
)
from app.validators import MAX_REVIEW_LENGTH, validate_review


PAGE_OPTIONS = [
    "Dashboard",
    "Analyze Review",
    "Batch Analysis",
    "Analysis History",
    "About Model",
]
MAX_BATCH_REVIEWS = 20
SAMPLE_REVIEWS = {
    "Positive": (
        "This movie was absolutely fantastic and wonderful. "
        "I loved every moment of it."
    ),
    "Negative": (
        "This movie was terrible, boring and disappointing. "
        "I hated every minute of it."
    ),
    "Neutral": (
        "A man enters a room and sits at a table. He reads a letter, looks "
        "out the window, and leaves. Later, another person enters the same "
        "room and places a book on the table."
    ),
}


def initialize_state() -> None:
    defaults = {
        "active_page": "Analyze Review",
        "review_text": "",
        "analysis_result": None,
        "analysis_error": None,
        "batch_text": "",
        "batch_result": None,
        "batch_error": None,
        "batch_file": None,
        "analysis_history": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def navigate_to(page: str) -> None:
    st.session_state.active_page = page


def set_sample_review(review: str) -> None:
    st.session_state.review_text = review
    st.session_state.analysis_result = None
    st.session_state.analysis_error = None


def clear_review() -> None:
    st.session_state.review_text = ""
    st.session_state.analysis_result = None
    st.session_state.analysis_error = None


def invalidate_analysis() -> None:
    st.session_state.analysis_result = None
    st.session_state.analysis_error = None


def invalidate_batch_result() -> None:
    st.session_state.batch_result = None
    st.session_state.batch_error = None


def clear_batch_input() -> None:
    st.session_state.batch_text = ""
    st.session_state.batch_file = None
    st.session_state.batch_result = None
    st.session_state.batch_error = None


def clear_history() -> None:
    st.session_state.analysis_history = []


def record_analysis(review: str, result: dict[str, str | float]) -> None:
    entry = {
        "review": review,
        "sentiment": result["sentiment"],
        "score": result["score"],
        "confidence": result["confidence"],
        "created_at": datetime.now().astimezone().strftime("%b %d, %Y · %H:%M"),
    }
    st.session_state.analysis_history.insert(0, entry)


def render_sidebar() -> str:
    with st.sidebar:
        st.markdown(
            """
            <div class="brand-lockup">
                <div class="brand-mark">S</div>
                <div>
                    <div class="brand-name">SentimentAI</div>
                </div>
            </div>
            <div class="sidebar-section-label">Workspace</div>
            """,
            unsafe_allow_html=True,
        )
        selected_page = st.radio(
            "Navigation",
            PAGE_OPTIONS,
            key="active_page",
            label_visibility="collapsed",
        )
        st.markdown(
            """
            <div class="sidebar-section-label">Model status</div>
            <div class="model-status"><span class="status-dot"></span> Ready</div>
            <p class="brand-caption" style="margin:.75rem 0 0">
                Logistic Regression · TF-IDF
            </p>
            """,
            unsafe_allow_html=True,
        )
    return selected_page


def render_header(page: str) -> None:
    descriptions = {
        "Dashboard": ("Workspace overview", "Model performance and activity from this session."),
        "Analyze Review": ("Single review", "Classify a movie review with the saved sentiment model."),
        "Batch Analysis": ("Multiple reviews", "Analyze up to 20 reviews from text or a CSV file."),
        "Analysis History": ("This session", "Review the predictions made since this session began."),
        "About Model": ("Model card", "How the classifier was trained and how its labels are assigned."),
    }
    kicker, description = descriptions[page]
    status_label = "Model ready" if PREDICTION_MODE == "REAL" else "Model unavailable"
    st.markdown(f"""<div class="app-header"><div><div class="header-kicker">{kicker}</div>
    <h1>{page}</h1><p>{description}</p></div><div class="model-status"><span class="status-dot"></span>{status_label}</div></div>""", unsafe_allow_html=True)


def render_dashboard() -> None:
    st.markdown('<div class="eyebrow">IMDb ? held-out evaluation</div>', unsafe_allow_html=True)
    render_metric_cards([
        ("Training reviews", "39,665", "IMDb training split"),
        ("After deduplication", "49,582", "50,000 total ? 418 duplicates removed"),
        ("Test reviews", "9,917", "Held-out evaluation split"),
        ("Accuracy", "90.51%", "Held-out evaluation report"),
    ])

    history = st.session_state.analysis_history
    distribution_col, action_col = st.columns([7, 5], gap="medium")
    with distribution_col:
        st.markdown('<div class="section-heading">Sentiment distribution</div>', unsafe_allow_html=True)
        if history:
            st.caption(f"A snapshot of your analyzed reviews · {len(history)} reviews")
            for sentiment in ("Positive", "Negative", "Neutral"):
                count = sum(str(entry["sentiment"]) == sentiment for entry in history)
                percentage = count / len(history) * 100
                color = {
                    "Positive": "var(--positive)",
                    "Negative": "var(--negative)",
                    "Neutral": "var(--neutral)",
                }[sentiment]
                st.markdown(
                    f'<div class="distribution-row">'
                    f'<div class="distribution-label"><span>{sentiment}</span>'
                    f'<span>{count} · {percentage:.0f}%</span></div>'
                    f'<div class="distribution-track"><div style="width:{percentage}%;background:{color}"></div></div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div class="empty-state">'
                '<div class="section-heading">No reviews analyzed yet</div>'
                '<p class="section-copy">Your sentiment breakdown will appear after your first analysis.</p>'
                '</div>',
                unsafe_allow_html=True,
            )
        st.caption(
            "Based on reviews analyzed in this session. "
            "Neutral is threshold-derived, not a trained class."
        )

    with action_col:
        st.markdown('<div class="section-heading">Analyze a new review</div>', unsafe_allow_html=True)
        st.caption("Classify an English-language movie review.")
        st.button(
            "Analyze a review",
            key="dashboard_analyze",
            on_click=navigate_to,
            args=("Analyze Review",),
        )

    st.markdown('<div class="section-heading">Recent analysis</div>', unsafe_allow_html=True)
    if history:
        rows = [
            {
                "Review": str(entry["review"]).replace("\n", " "),
                "Sentiment": entry["sentiment"],
                "Confidence": f'{float(entry["confidence"]):.1%}',
                "Time": entry["created_at"],
            }
            for entry in history[:5]
        ]
        st.dataframe(rows, hide_index=True, width="stretch")
    else:
        st.markdown(
            '<div class="empty-state">'
            '<div class="section-heading">Your first review starts here</div>'
            '<p class="section-copy">Analyze a review and it will appear here.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
    st.caption(
        "Neutral is threshold-derived at positive probability 0.40–0.60; "
        "it is not a trained class."
    )


def render_analysis_result(
    result: dict[str, str | float],
    review: str,
) -> None:
    render_sentiment_result(
        str(result["sentiment"]),
        float(result["score"]),
        float(result["confidence"]),
    )
    with st.expander("View the analyzed review"):
        st.text(review)


def render_analyze_review() -> None:
    st.markdown('<div class="eyebrow">Review sentiment</div>', unsafe_allow_html=True)

    composer, result_panel = st.columns([1.08, 0.92], gap="medium")
    with composer:
        review = st.text_area(
            "Movie review",
            key="review_text",
            max_chars=MAX_REVIEW_LENGTH,
            height=180,
            placeholder="Paste your movie review here...",
            help=f"Use up to {MAX_REVIEW_LENGTH:,} characters.",
            on_change=invalidate_analysis,
        )
        st.markdown(
            f'<div class="character-count">{len(review):,} / {MAX_REVIEW_LENGTH:,} characters</div>',
            unsafe_allow_html=True,
        )

        st.caption("Example reviews")
        with st.container(horizontal=True):
            for sentiment, sample in SAMPLE_REVIEWS.items():
                st.button(
                    f"{sentiment} example",
                    key=f"sample_{sentiment.lower()}",
                    on_click=set_sample_review,
                    args=(sample,),
                )

        action_col, clear_col = st.columns([1, 1], gap="small")
        with action_col:
            analyze_clicked = st.button(
                "Analyze review",
                type="primary",
                key="analyze_sentiment",
                width="stretch",
            )
        with clear_col:
            st.button(
                "Clear",
                key="clear_review",
                on_click=clear_review,
                width="stretch",
            )

        if analyze_clicked:
            is_valid, message = validate_review(review)
            if not is_valid:
                st.session_state.analysis_result = None
                st.session_state.analysis_error = message
            else:
                try:
                    with st.spinner("Analyzing with the saved model..."):
                        result = predict_review(review)
                    st.session_state.analysis_result = {
                        "review": review,
                        **result,
                    }
                    st.session_state.analysis_error = None
                    record_analysis(review, result)
                except PredictionError as exc:
                    st.session_state.analysis_result = None
                    st.session_state.analysis_error = (
                        f"Could not analyze this review: {exc}"
                    )

    with result_panel:
        st.markdown('<div class="section-heading">Result</div>', unsafe_allow_html=True)
        result = st.session_state.analysis_result
        if result:
            render_analysis_result(result, str(result["review"]))
        elif st.session_state.analysis_error:
            st.error(st.session_state.analysis_error)
        else:
            st.markdown(
                """
                <div class="empty-state result-empty">
                    <div class="section-heading">Your result will appear here</div>
                    <p class="section-copy">
                        Enter a review and choose Analyze sentiment to see
                        its classification, positive-class score, and confidence.
                        Neutral means the positive-class probability is between 0.40 and 0.60.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_batch_analysis() -> None:
    st.markdown('<div class="eyebrow">Multi-review workspace</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Batch analysis</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-copy">Separate reviews with a line containing '
        "<code>---</code>. Each review can include multiple lines; up to "
        f"{MAX_REVIEW_LENGTH:,} characters per review and {MAX_BATCH_REVIEWS} reviews per batch.</p>",
        unsafe_allow_html=True,
    )
    text = st.text_area(
        "Reviews",
        key="batch_text",
        height=160,
        placeholder=(
            "Paste a review here...\n\n"
            "---\n\n"
            "Paste another review here..."
        ),
        on_change=invalidate_batch_result,
    )
    uploaded_file = st.file_uploader(
        "Or upload a CSV with a review column",
        type=["csv"],
        key="batch_file",
        on_change=invalidate_batch_result,
    )
    reviews: list[str] = []
    try:
        if uploaded_file is not None:
            if text.strip():
                st.warning("Use either the text input or a CSV file, not both.")
            else:
                reviews = parse_csv_reviews(uploaded_file.getvalue())
        else:
            reviews = parse_delimited_reviews(text)
    except ValueError as exc:
        st.error(str(exc))

    st.caption(f"{len(reviews)} / {MAX_BATCH_REVIEWS} reviews detected ? one review per block")
    if len(reviews) > MAX_BATCH_REVIEWS:
        st.warning(f"Please limit a batch to {MAX_BATCH_REVIEWS} reviews.")
    if reviews and all(len(review) <= MAX_REVIEW_LENGTH for review in reviews):
        analyze_clicked = st.button(
            "Analyze batch",
            type="primary",
            key="analyze_batch",
        )
    else:
        analyze_clicked = st.button(
            "Analyze batch",
            type="primary",
            key="analyze_batch",
            disabled=True,
        )
        if reviews and any(len(review) > MAX_REVIEW_LENGTH for review in reviews):
            st.warning(
                f"Each review must be no longer than {MAX_REVIEW_LENGTH:,} characters."
            )
    st.button(
        "Clear batch input",
        key="clear_batch_input",
        on_click=clear_batch_input,
    )

    if analyze_clicked:
        try:
            if len(reviews) > MAX_BATCH_REVIEWS:
                raise PredictionError(
                    f"Please limit a batch to {MAX_BATCH_REVIEWS} reviews."
                )
            with st.spinner(f"Analyzing {len(reviews)} reviews..."):
                results = predict_batch_reviews(reviews)
            st.session_state.batch_result = [
                {"review": review, **result}
                for review, result in zip(reviews, results)
            ]
            for entry in st.session_state.batch_result:
                record_analysis(entry["review"], entry)
            st.session_state.batch_error = None
        except PredictionError as exc:
            st.session_state.batch_result = None
            st.session_state.batch_error = f"Could not analyze this batch: {exc}"

    if st.session_state.batch_error:
        st.error(st.session_state.batch_error)
    if st.session_state.batch_result:
        st.markdown('<div class="section-heading">Batch results</div>', unsafe_allow_html=True)
        rows = [
            {
                "Sentiment": entry["sentiment"],
                "Score": f'{entry["score"]:.1%}',
                "Confidence": f'{entry["confidence"]:.1%}',
                "Review": entry["review"][:220],
            }
            for entry in st.session_state.batch_result
        ]
        st.dataframe(rows, hide_index=True, width="stretch")
        st.download_button(
            "Download results CSV",
            data=_batch_results_csv(st.session_state.batch_result),
            file_name="sentiment-analysis-results.csv",
            mime="text/csv",
        )


def _batch_results_csv(results: list[dict[str, str | float]]) -> str:
    buffer = StringIO()
    writer = csv.DictWriter(
        buffer,
        fieldnames=("review", "sentiment", "score", "confidence"),
    )
    writer.writeheader()
    writer.writerows(results)
    return buffer.getvalue()


def render_history() -> None:
    history = st.session_state.analysis_history
    title_col, clear_col = st.columns([3, 1])
    with title_col:
        st.markdown('<div class="eyebrow">This session</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">Analysis history</div>', unsafe_allow_html=True)
    with clear_col:
        st.button(
            "Clear history",
            key="clear_history",
            width="stretch",
            disabled=not history,
            on_click=clear_history,
        )

    if not history:
        st.info("Your completed analyses will appear here for this session.")
        return

    st.caption(f"{len(history)} review{'s' if len(history) != 1 else ''} analyzed · newest first")
    for index, entry in enumerate(history):
        style = {
            "Positive": ("#34d399", "Positive"),
            "Negative": ("#fb7185", "Negative"),
            "Neutral": ("#fbbf24", "Neutral"),
        }[str(entry["sentiment"])]
        review_preview = str(entry["review"]).replace("\n", " ")
        if len(review_preview) > 220:
            review_preview = review_preview[:217] + "..."
        review_preview = escape(review_preview)
        st.markdown(
            f"""
            <div class="history-card">
                <div class="history-topline">
                    <strong style="color:{style[0]}">{style[1]}</strong>
                    <span class="metric-note">{entry['created_at']}</span>
                </div>
                <div class="history-review">{review_preview}</div>
                <div class="metric-note" style="margin-top:.65rem">
                    Score {entry['score']:.1%} · Confidence {entry['confidence']:.1%}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander(f"Full review {index + 1}"):
            st.text(entry["review"])


def main() -> None:
    st.set_page_config(
        page_title="SentimentAI · Movie Review Intelligence",
        page_icon="✦",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    initialize_state()
    inject_global_styles()
    selected_page = render_sidebar()
    render_header(selected_page)

    if selected_page == "Dashboard":
        render_dashboard()
    elif selected_page == "Analyze Review":
        render_analyze_review()
    elif selected_page == "Batch Analysis":
        render_batch_analysis()
    elif selected_page == "Analysis History":
        render_history()
    else:
        render_model_info()


main()
