from typing import Final

import streamlit as st


SENTIMENT_STYLES: Final = {
    "Positive": ("#e8f7ed", "#176b37", "&#128578;"),
    "Negative": ("#fdecec", "#a61b1b", "&#128542;"),
    "Neutral": ("#fff3c4", "#664d00", "&#128528;"),
}


def render_sentiment_result(label: str, score: float, confidence: float) -> None:
    """Render a clearly styled sentiment prediction card."""
    if label not in SENTIMENT_STYLES:
        raise ValueError(f"Unsupported sentiment label: {label}")
    if not 0.0 <= score <= 1.0 or not 0.0 <= confidence <= 1.0:
        raise ValueError("Prediction score and confidence must be between 0 and 1.")

    background, text_color, icon = SENTIMENT_STYLES[label]
    score_percent = f"{score * 100:.1f}%"
    confidence_percent = f"{confidence * 100:.1f}%"

    st.markdown(
        f"""
        <div style="
            background-color: {background};
            border-left: 6px solid {text_color};
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            margin-top: 0.5rem;
            color: {text_color};
        ">
            <p style="margin: 0; font-size: 0.95rem; font-weight: 600;">Prediction</p>
            <p style="margin: 0.25rem 0 0.35rem; font-size: 2rem; font-weight: 750;">
                {icon} {label}
            </p>
            <p style="margin: 0.25rem 0 0; font-size: 1rem;">Score (positive probability): <strong>{score_percent}</strong></p>
            <p style="margin: 0; font-size: 1rem;">Confidence: <strong>{confidence_percent}</strong></p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_model_info() -> None:
    """Render concise model and project information without implying live use."""
    st.markdown("### Model information")
    st.markdown(
        """
        - **Trained model:** Logistic Regression with TF-IDF features
        - **Evaluation accuracy:** 90.51% (reported evaluation result)
        - **Training data:** IMDb movie reviews
        - **App integration:** Connected to the saved Logistic Regression model
        - **Score:** Positive-class probability; neutral is assigned using probability thresholds
        """
    )
