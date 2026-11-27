from html import escape
import math
from typing import Final

import streamlit as st


SENTIMENT_STYLES: Final = {
    "Positive": {
        "background": "#0d2b27",
        "border": "#34d399",
        "text": "#c7f9e9",
        "icon": "✦",
        "description": "Your review expresses an overall positive sentiment.",
    },
    "Negative": {
        "background": "#301c2b",
        "border": "#fb7185",
        "text": "#ffe0e7",
        "icon": "−",
        "description": "The review contains predominantly negative sentiment.",
    },
    "Neutral": {
        "background": "#302817",
        "border": "#fbbf24",
        "text": "#fff2c2",
        "icon": "≈",
        "description": "The review falls within the model's neutral threshold range.",
    },
}


def inject_global_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
            --page: #080d1b;
            --panel: rgba(17, 25, 46, 0.88);
            --panel-strong: #111a30;
            --border: rgba(151, 166, 204, 0.16);
            --text: #eef2ff;
            --muted: #a4afc8;
            --violet: #9c7bff;
            --blue: #638bff;
        }
        html, body, [class*="css"] {
            font-family: Inter, ui-sans-serif, system-ui, -apple-system,
                         BlinkMacSystemFont, "Segoe UI", sans-serif;
        }
        .stApp {
            background:
                radial-gradient(ellipse at 82% 0%, rgba(84, 76, 197, .19), transparent 34%),
                radial-gradient(ellipse at 6% 34%, rgba(50, 93, 177, .12), transparent 28%),
                var(--page);
            color: var(--text);
        }
        .stApp, .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2,
        .stApp h3, .stApp h4, [data-testid="stMarkdownContainer"] {
            color: var(--text);
        }
        .main .block-container {
            max-width: 1220px;
            padding: 2rem 2.4rem 4rem;
        }
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0b1122 0%, #0c1428 100%);
            border-right: 1px solid var(--border);
        }
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: var(--muted);
        }
        section[data-testid="stSidebar"] [role="radiogroup"] {
            gap: .35rem;
        }
        section[data-testid="stSidebar"] [role="radiogroup"] label {
            border: 1px solid transparent;
            border-radius: 12px;
            padding: .55rem .75rem;
            transition: background .18s ease, border-color .18s ease;
        }
        section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
            background: rgba(129, 146, 190, .1);
        }
        section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
            background: rgba(124, 101, 238, .17);
            border-color: rgba(156, 123, 255, .32);
        }
        [data-testid="stCaption"], [data-testid="stCaption"] p,
        .muted, .muted p {
            color: var(--muted) !important;
        }
        .brand-lockup {
            display: flex;
            align-items: center;
            gap: .75rem;
            margin: .25rem 0 2rem;
        }
        .brand-mark {
            display: grid;
            place-items: center;
            width: 42px;
            height: 42px;
            border: 1px solid rgba(173, 155, 255, .42);
            border-radius: 14px;
            background: linear-gradient(145deg, rgba(142, 113, 255, .35), rgba(72, 112, 231, .16));
            color: #eee9ff;
            font-size: 1.35rem;
            box-shadow: 0 8px 26px rgba(89, 72, 186, .2);
        }
        .brand-name {
            color: #f3f5ff;
            font-size: 1.08rem;
            font-weight: 750;
            letter-spacing: -.035em;
        }
        .brand-name span { color: #b7a5ff; }
        .brand-caption {
            color: #8e9bb8;
            font-size: .73rem;
            margin-top: .15rem;
        }
        .sidebar-section-label {
            color: #73809f;
            font-size: .68rem;
            font-weight: 750;
            letter-spacing: .13em;
            margin: 0 0 .55rem .4rem;
            text-transform: uppercase;
        }
        .model-status, .status-pill {
            align-items: center;
            background: rgba(52, 211, 153, .09);
            border: 1px solid rgba(52, 211, 153, .22);
            border-radius: 999px;
            color: #a7f3d0;
            display: inline-flex;
            font-size: .76rem;
            font-weight: 650;
            gap: .48rem;
            padding: .42rem .72rem;
        }
        .status-dot {
            background: #34d399;
            border-radius: 50%;
            box-shadow: 0 0 0 4px rgba(52, 211, 153, .12);
            height: 7px;
            width: 7px;
        }
        .app-header {
            align-items: center;
            border-bottom: 1px solid var(--border);
            display: flex;
            justify-content: space-between;
            margin: .05rem 0 2rem;
            padding: .1rem 0 1.45rem;
        }
        .header-kicker, .eyebrow {
            color: #b3a2ff;
            font-size: .72rem;
            font-weight: 750;
            letter-spacing: .13em;
            text-transform: uppercase;
        }
        .app-header h1 {
            color: #f5f6ff;
            font-size: clamp(2rem, 3.2vw, 2.75rem);
            font-weight: 760;
            letter-spacing: -.055em;
            line-height: 1.08;
            margin: .45rem 0 .55rem;
        }
        .app-header p {
            color: var(--muted);
            font-size: 1rem;
            margin: 0;
        }
        .panel {
            background: linear-gradient(145deg, rgba(20, 29, 52, .94), rgba(14, 21, 39, .92));
            border: 1px solid var(--border);
            border-radius: 20px;
            box-shadow: 0 18px 48px rgba(0, 0, 0, .18);
            padding: 1.25rem 1.35rem;
        }
        .hero-panel {
            background:
                radial-gradient(ellipse at 100% 0%, rgba(129, 100, 243, .19), transparent 47%),
                linear-gradient(135deg, rgba(24, 32, 59, .98), rgba(14, 22, 42, .94));
            border: 1px solid rgba(158, 143, 235, .23);
            border-radius: 22px;
            box-shadow: 0 22px 65px rgba(0, 0, 0, .22);
            padding: clamp(1.35rem, 3vw, 2.2rem);
        }
        .hero-panel h2 {
            color: #f5f6ff;
            font-size: clamp(1.55rem, 2.8vw, 2.25rem);
            letter-spacing: -.045em;
            line-height: 1.2;
            margin: .45rem 0 .65rem;
        }
        .hero-panel p { color: #aeb9d1; line-height: 1.65; }
        .metric-note { color: #8492b0; font-size: .74rem; margin-top: .28rem; }
        .section-heading {
            color: #f1f3ff;
            font-size: 1.25rem;
            font-weight: 700;
            letter-spacing: -.025em;
            margin: 1.1rem 0 .25rem;
        }
        .section-copy { color: var(--muted); line-height: 1.6; margin-bottom: 1rem; }
        div[data-testid="stTextArea"] label {
            color: #e7eaff;
            font-weight: 650;
        }
        div[data-testid="stTextArea"] textarea {
            background: rgba(7, 12, 25, .75);
            border: 1px solid rgba(151, 166, 204, .25);
            border-radius: 15px;
            color: #f1f4ff;
            font-size: .98rem;
            line-height: 1.65;
            min-height: 220px;
            padding: 1rem;
        }
        div[data-testid="stTextArea"] textarea:focus {
            border-color: #9c7bff;
            box-shadow: 0 0 0 1px rgba(156, 123, 255, .42);
        }
        div[data-testid="stTextArea"] textarea::placeholder {
            color: #8290ad;
            opacity: 1;
        }
        div[data-testid="stButton"] button {
            background: rgba(126, 142, 182, .08);
            border: 1px solid rgba(151, 166, 204, .22);
            border-radius: 12px;
            color: #e8ebfa;
            font-weight: 650;
            min-height: 42px;
            transition: transform .16s ease, border-color .16s ease, background .16s ease;
        }
        div[data-testid="stButton"] button:hover {
            background: rgba(132, 112, 232, .16);
            border-color: rgba(172, 151, 255, .52);
            color: #fff;
            transform: translateY(-1px);
        }
        div[data-testid="stButton"] button[kind="primary"] {
            background: linear-gradient(105deg, #7959e8, #4f76e9);
            border: 1px solid rgba(188, 171, 255, .4);
            box-shadow: 0 10px 24px rgba(97, 76, 201, .23);
            color: white;
        }
        .character-count {
            color: #9eabc5;
            font-size: .77rem;
            text-align: right;
        }
        .result-card {
            border: 1px solid var(--result-border);
            border-radius: 19px;
            margin-top: .5rem;
            padding: 1.3rem 1.4rem;
        }
        .result-label {
            color: var(--result-text);
            font-size: .75rem;
            font-weight: 750;
            letter-spacing: .12em;
            text-transform: uppercase;
        }
        .result-title {
            align-items: center;
            color: var(--result-text);
            display: flex;
            font-size: clamp(1.8rem, 4vw, 2.45rem);
            font-weight: 780;
            gap: .65rem;
            letter-spacing: -.05em;
            margin: .3rem 0 .25rem;
        }
        .result-description { color: #d3d9e8; margin: 0 0 1.2rem; }
        .result-stats { display: grid; gap: .9rem; grid-template-columns: 1fr 1fr; }
        .result-stat {
            background: rgba(5, 10, 20, .22);
            border: 1px solid rgba(255, 255, 255, .08);
            border-radius: 12px;
            color: #c4cce0;
            padding: .8rem .9rem;
        }
        .result-stat strong { color: #fff; display: block; font-size: 1.12rem; margin-top: .25rem; }
        .score-track {
            background: rgba(5, 10, 20, .45);
            border-radius: 99px;
            height: 9px;
            margin-top: .85rem;
            overflow: hidden;
        }
        .score-fill {
            background: linear-gradient(90deg, #7a5ce8, #61a5ff);
            border-radius: inherit;
            height: 100%;
        }
        .history-card {
            background: rgba(18, 27, 49, .82);
            border: 1px solid var(--border);
            border-radius: 16px;
            margin: .65rem 0;
            padding: 1rem 1.1rem;
        }
        .history-topline { align-items: center; display:flex; justify-content:space-between; }
        .history-review { color:#c2cbe0; line-height:1.55; margin-top:.55rem; }
        [data-testid="stDataFrame"] { border: 1px solid var(--border); border-radius: 14px; }
        [data-testid="stExpander"] {
            background: rgba(16, 24, 44, .7);
            border: 1px solid var(--border);
            border-radius: 13px;
        }
        [data-testid="stAlert"] { border-radius: 12px; }
        @media (max-width: 760px) {
            .main .block-container { padding: 1.2rem 1rem 2.5rem; }
            .app-header { align-items: flex-start; gap: 1rem; }
            .app-header .status-pill { margin-top: .25rem; }
            .result-stats { grid-template-columns: 1fr; }
            .brand-lockup { margin-bottom: 1rem; }
        }
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation-duration: .01ms !important;
                transition-duration: .01ms !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sentiment_result(label: str, score: float, confidence: float) -> None:
    if label not in SENTIMENT_STYLES:
        raise ValueError(f"Unsupported sentiment label: {label}")
    if (
        not math.isfinite(score)
        or not math.isfinite(confidence)
        or not 0.0 <= score <= 1.0
        or not 0.0 <= confidence <= 1.0
    ):
        raise ValueError("Prediction score and confidence must be between 0 and 1.")

    style = SENTIMENT_STYLES[label]
    score_percent = f"{score * 100:.1f}%"
    confidence_percent = f"{confidence * 100:.1f}%"
    safe_label = escape(label)
    st.markdown(
        f"""
        <div class="result-card" style="
            --result-border: {style['border']};
            --result-text: {style['text']};
            background: {style['background']};
        ">
            <div class="result-label">Prediction</div>
            <div class="result-title"><span>{style['icon']}</span>{safe_label}</div>
            <p class="result-description">{style['description']}</p>
            <div class="result-stats">
                <div class="result-stat">Positive-class score<strong>{score_percent}</strong></div>
                <div class="result-stat">Prediction confidence<strong>{confidence_percent}</strong></div>
            </div>
            <div class="score-track" role="progressbar"
                 aria-label="Positive-class score" aria-valuemin="0"
                 aria-valuemax="100" aria-valuenow="{score * 100:.1f}">
                <div class="score-fill" style="width: {score * 100:.1f}%;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if label == "Neutral":
        st.caption(
            "Neutral is threshold-derived; this confidence is not a probability "
            "from a separately trained neutral class."
        )


def render_metric_cards(cards: list[tuple[str, str, str]]) -> None:
    for start in range(0, len(cards), 3):
        row = cards[start : start + 3]
        columns = st.columns(len(row), gap="small")
        for column, (label, value, note) in zip(columns, row):
            with column:
                with st.container(border=True):
                    st.metric(label=label, value=value)
                    st.caption(note)


def render_model_info() -> None:
    render_metric_cards(
        [
            ("Model", "Logistic Regression", "Saved binary classifier"),
            ("Features", "TF-IDF", "Unigrams and bigrams"),
            ("Dataset", "IMDb", "50,000 movie reviews"),
            ("Evaluation", "90.51%", "Reported held-out accuracy"),
            ("Trained classes", "2", "Positive and negative"),
            ("App labels", "3", "Neutral is threshold-derived"),
        ]
    )
    st.markdown(
        """
        <div class="panel">
            <div class="eyebrow">How it works</div>
            <p class="section-copy" style="margin:.55rem 0 0">
                Review text is cleaned with the project's shared preprocessing,
                transformed by the saved TF-IDF vectorizer, and scored by the
                trained Logistic Regression model. Positive-class scores above
                0.60 are positive, below 0.40 are negative, and the interval
                between them is reported as neutral.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
