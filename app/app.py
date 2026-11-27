from pathlib import Path
import sys

import streamlit as st


# Ensure the repository root is importable when Streamlit runs app/app.py.
ROOT_DIR = Path(__file__).resolve().parent.parent
if not sys.path or sys.path[0] != str(ROOT_DIR):
    sys.path.insert(0, str(ROOT_DIR))

from app.components import render_model_info, render_sentiment_result
from app.validators import MAX_REVIEW_LENGTH, validate_review
from app.prediction_service import PREDICTION_MODE, PredictionError, predict_review


def clear_review() -> None:
    st.session_state.review_text = ""
    st.session_state.pop("prediction", None)


st.set_page_config(
    page_title="Sentiment Analysis of Movie Reviews",
    page_icon="🎬",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background: #f7f9fc;
        color: #172b4d;
    }
    .main .block-container {
        max-width: 980px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    h1, h2, h3, p, li, label, [data-testid="stMarkdownContainer"] {
        color: #172b4d;
    }
    div[data-testid="stTextArea"] textarea {
        border-radius: 10px;
        border: 1px solid #94a3b8;
        min-height: 260px;
        font-size: 1rem;
        color: #172b4d;
        background-color: #ffffff;
    }
    div[data-testid="stTextArea"] textarea::placeholder {
        color: #58677a;
        opacity: 1;
    }
    [data-testid="stCaption"],
    [data-testid="stCaption"] p,
    .project-description {
        color: #475569 !important;
    }
    div[data-testid="stButton"] button {
        border-radius: 8px;
        min-height: 44px;
        font-weight: 650;
        color: #172b4d;
        border-color: #94a3b8;
    }
    div[data-testid="stButton"] button[kind="primary"] {
        background-color: #1d4ed8;
        color: #ffffff;
        border-color: #1d4ed8;
    }
    .project-description {
        font-size: 1.02rem;
        margin-bottom: 1.25rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Sentiment Analysis of Movie Reviews")
st.markdown(
    """
    <p class="project-description">
    Paste a movie review below to classify its overall sentiment as
    <strong>Positive</strong>, <strong>Negative</strong>, or <strong>Neutral</strong>.
    </p>
    """,
    unsafe_allow_html=True,
)

if "review_text" not in st.session_state:
    st.session_state.review_text = ""
if "prediction" not in st.session_state:
    st.session_state.prediction = None

left, right = st.columns([3, 1], gap="large")

with left:
    review = st.text_area(
        "Movie review",
        key="review_text",
        max_chars=MAX_REVIEW_LENGTH,
        height=260,
        placeholder="Example: The movie had a brilliant story, excellent performances, and unforgettable scenes...",
    )

    current_length = len(review)
    st.caption(f"{current_length:,} / {MAX_REVIEW_LENGTH:,} characters")

    predict_col, clear_col, _ = st.columns([1, 1, 3])
    with predict_col:
        predict_clicked = st.button(
            "Predict Sentiment",
            type="primary",
            use_container_width=True,
        )
    with clear_col:
        st.button(
            "Clear",
            use_container_width=True,
            on_click=clear_review,
        )

    if predict_clicked:
        is_valid, error_message = validate_review(review)
        if not is_valid:
            st.session_state.prediction = None
            st.error(error_message)
        else:
            try:
                st.session_state.prediction = predict_review(review)
            except PredictionError as exc:
                st.session_state.prediction = None
                st.error(f"Prediction unavailable: {exc}")

    if st.session_state.prediction:
        prediction = st.session_state.prediction
        render_sentiment_result(
            prediction["sentiment"],
            prediction["score"],
            prediction["confidence"],
        )

with right:
    st.markdown(
        """
        ### About this project
        This Streamlit application demonstrates a text sentiment classifier
        built for a college machine learning project.
        """
    )
    render_model_info()

    if PREDICTION_MODE == "REAL":
        st.success("REAL model mode: predictions use the saved Logistic Regression model.")
    else:
        st.warning(
            "MOCK prediction mode: results are illustrative, not model predictions."
        )
