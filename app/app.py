from datetime import datetime
from html import escape
from pathlib import Path
import re
import sys


ROOT_DIR = Path(__file__).resolve().parent.parent
if not sys.path or sys.path[0] != str(ROOT_DIR):
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from app.components import (
    inject_global_styles,
    render_metric_cards,
    render_model_info,
    render_sentiment_result,
)
from app.dashboard_metrics import load_dashboard_metrics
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
        "batch_text": "",
        "batch_result": None,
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


def clear_review() -> None:
    st.session_state.review_text = ""
    st.session_state.analysis_result = None


def invalidate_analysis() -> None:
    st.session_state.analysis_result = None


def invalidate_batch_result() -> None:
    st.session_state.batch_result = None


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
                <div class="brand-mark">✦</div>
                <div>
                    <div class="brand-name">Sentiment<span>AI</span></div>
                    <div class="brand-caption">Movie review intelligence</div>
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
        st.markdown("---")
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
        st.markdown(
            '<p class="brand-caption" style="margin-top:2rem">'
            "Powered by the saved IMDb review model</p>",
            unsafe_allow_html=True,
        )
    return selected_page


def render_header() -> None:
    status_label = "REAL MODEL" if PREDICTION_MODE == "REAL" else "MOCK MODEL"
    status_class = "model-status" if PREDICTION_MODE == "REAL" else "status-pill"
    st.markdown(
        f"""
        <div class="app-header">
            <div>
                <div class="header-kicker">AI-powered movie review sentiment analysis</div>
                <h1>SentimentAI</h1>
                <p>Understand the emotion behind every review.</p>
            </div>
            <div class="{status_class}">
                <span class="status-dot"></span>{status_label} · Ready
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard() -> None:
    st.markdown(
        """
        <div class="hero-panel">
            <div class="eyebrow">Your review intelligence workspace</div>
            <h2>Understand the emotion behind every review.</h2>
            <p>
                Explore movie feedback with a real Logistic Regression model.
                Analyze a review, compare a batch, or revisit your recent results.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_metric_cards(load_dashboard_metrics())
    action_col, recent_col = st.columns([1.1, 1], gap="large")
    with action_col:
        st.markdown(
            """
            <div class="panel">
                <div class="eyebrow">Start here</div>
                <div class="section-heading">Analyze a movie review</div>
                <p class="section-copy">
                    Paste a review and get its sentiment, positive-class score,
                    and prediction confidence.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button(
            "✦  Analyze a review",
            type="primary",
            use_container_width=True,
            key="dashboard_analyze",
            on_click=navigate_to,
            args=("Analyze Review",),
        )
    with recent_col:
        history = st.session_state.analysis_history
        if history:
            latest = history[0]
            st.markdown('<div class="eyebrow">Latest analysis</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="section-heading">{latest["sentiment"]} sentiment</div>',
                unsafe_allow_html=True,
            )
            st.caption(
                f'Score {latest["score"]:.1%} · Confidence {latest["confidence"]:.1%}'
            )
            st.text(latest["review"][:260])
        else:
            st.markdown(
                """
                <div class="panel">
                    <div class="eyebrow">Your workspace</div>
                    <div class="section-heading">No analyses yet</div>
                    <p class="section-copy">
                        Your latest results will appear here. History stays in
                        this browser session and is not sent to a database.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_analysis_result(
    result: dict[str, str | float],
    review: str,
) -> None:
    st.markdown('<div class="section-heading">Analysis result</div>', unsafe_allow_html=True)
    render_sentiment_result(
        str(result["sentiment"]),
        float(result["score"]),
        float(result["confidence"]),
    )
    with st.expander("View the analyzed review"):
        st.text(review)


def render_analyze_review() -> None:
    st.markdown('<div class="eyebrow">Single review</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Analyze a review</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-copy">Paste a movie review to see what the saved model detects.</p>',
        unsafe_allow_html=True,
    )

    sample_columns = st.columns(3)
    for column, (sentiment, review) in zip(sample_columns, SAMPLE_REVIEWS.items()):
        with column:
            st.button(
                f"Use {sentiment.lower()} example",
                key=f"sample_{sentiment.lower()}",
                use_container_width=True,
                on_click=set_sample_review,
                args=(review,),
            )

    review = st.text_area(
        "Movie review",
        key="review_text",
        max_chars=MAX_REVIEW_LENGTH,
        height=225,
        placeholder="Paste your movie review here...",
        help=f"Use up to {MAX_REVIEW_LENGTH:,} characters.",
        on_change=invalidate_analysis,
    )
    st.markdown(
        f'<div class="character-count">{len(review):,} / {MAX_REVIEW_LENGTH:,} characters</div>',
        unsafe_allow_html=True,
    )

    analyze_col, clear_col, _ = st.columns([1.35, 1, 3], gap="small")
    with analyze_col:
        analyze_clicked = st.button(
            "✦  Analyze Sentiment",
            type="primary",
            key="analyze_sentiment",
            use_container_width=True,
        )
    with clear_col:
        st.button(
            "Clear input",
            key="clear_review",
            use_container_width=True,
            on_click=clear_review,
        )

    if analyze_clicked:
        is_valid, message = validate_review(review)
        if not is_valid:
            st.session_state.analysis_result = None
            st.error(message)
        else:
            try:
                with st.spinner("Analyzing with the saved model..."):
                    result = predict_review(review)
                st.session_state.analysis_result = {
                    "review": review,
                    **result,
                }
                record_analysis(review, result)
            except PredictionError as exc:
                st.session_state.analysis_result = None
                st.error(f"Could not analyze this review: {exc}")

    result = st.session_state.analysis_result
    if result:
        render_analysis_result(result, str(result["review"]))


def parse_batch_input(text: str) -> list[str]:
    return [
        review.strip()
        for review in re.split(r"(?m)^\s*---\s*$", text)
        if review.strip()
    ]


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
        height=260,
        placeholder=(
            "Paste the first review here...\n"
            "---\n"
            "Paste the next review here..."
        ),
        on_change=invalidate_batch_result,
    )
    reviews = parse_batch_input(text)
    st.caption(f"{len(reviews)} / {MAX_BATCH_REVIEWS} reviews detected")
    analyze_clicked = st.button(
        "Analyze batch",
        type="primary",
        key="analyze_batch",
        disabled=not reviews or len(reviews) > MAX_BATCH_REVIEWS,
    )

    if analyze_clicked:
        try:
            with st.spinner(f"Analyzing {len(reviews)} reviews..."):
                results = predict_batch_reviews(reviews)
            st.session_state.batch_result = [
                {"review": review, **result}
                for review, result in zip(reviews, results)
            ]
            for entry in st.session_state.batch_result:
                record_analysis(entry["review"], entry)
        except PredictionError as exc:
            st.session_state.batch_result = None
            st.error(f"Could not analyze this batch: {exc}")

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
        st.dataframe(rows, hide_index=True, use_container_width=True)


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
            use_container_width=True,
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
    render_header()

    if selected_page == "Dashboard":
        render_dashboard()
    elif selected_page == "Analyze Review":
        render_analyze_review()
    elif selected_page == "Batch Analysis":
        render_batch_analysis()
    elif selected_page == "Analysis History":
        render_history()
    else:
        st.markdown('<div class="eyebrow">Model card</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">About the model</div>', unsafe_allow_html=True)
        render_model_info()


main()
