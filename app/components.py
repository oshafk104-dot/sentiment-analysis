from html import escape
import math
from typing import Final

import streamlit as st


SENTIMENT_STYLES: Final = {
    "Positive": {"border": "#5fa37a", "description": "The model classifies this review as positive."},
    "Negative": {"border": "#c4605a", "description": "The model classifies this review as negative."},
    "Neutral": {"border": "#8a8f98", "description": "Positive-class probability falls between 0.40 and 0.60."},
}


def inject_global_styles() -> None:
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    :root{color-scheme:dark;--bg:#141414;--sidebar:#101010;--surface:#1b1b1b;--input:#222;--border:#2a2a2a;--text:#ededed;--secondary:#a0a0a0;--muted:#6b6b6b;--accent:#d9822b;--hover:#e39445;--positive:#5fa37a;--negative:#c4605a;--neutral:#8a8f98}
    html,body,.stApp,[data-testid="stAppViewContainer"]{font-family:Inter,system-ui,sans-serif;font-variant-numeric:tabular-nums}
    /* Keep Streamlit's Material Symbols font intact for the sidebar/header controls. */
    .material-symbols-rounded,.material-symbols-outlined{font-family:"Material Symbols Rounded"!important;font-weight:normal;font-style:normal;font-size:24px;line-height:1;letter-spacing:normal;text-transform:none;white-space:nowrap;direction:ltr;font-feature-settings:"liga";-webkit-font-feature-settings:"liga";-webkit-font-smoothing:antialiased}
    .stApp{background:var(--bg);color:var(--text);overflow-x:clip}.stApp p,.stApp label,h1,h2,h3{color:var(--text)}#MainMenu,footer{display:none}
    [data-testid="stMainBlockContainer"]{width:100%;max-width:1120px;box-sizing:border-box;padding:24px clamp(18px,3vw,36px) 40px;margin-inline:auto;min-width:0}
    [data-testid="stSidebar"]{background:var(--sidebar);border-right:1px solid var(--border);width:232px!important;min-width:0!important;box-sizing:border-box}
    [data-testid="stSidebarContent"]{padding:24px 16px}[data-testid="stSidebarUserContent"]{padding:0;min-width:0}
    .brand-lockup{display:flex;align-items:center;margin:0 12px 30px}.brand-name{font-size:16px;font-weight:600;letter-spacing:-.2px;color:var(--text)}.brand-mark{display:none}
    .sidebar-section-label,.eyebrow,.header-kicker{color:var(--muted);font-size:12px;letter-spacing:.04em;margin-bottom:9px}
    section[data-testid="stSidebar"] [role="radiogroup"]{gap:5px}section[data-testid="stSidebar"] [role="radiogroup"] label{min-height:38px;border-radius:5px;color:var(--secondary);padding:9px 12px;border-left:2px solid transparent;transition:background .15s,color .15s}
    section[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:#1b1b1b;color:var(--text)}section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:#1b1b1b;color:var(--text);border-left-color:var(--accent);font-weight:600}
    .model-status,.status-pill{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--border);border-radius:5px;padding:7px 10px;color:var(--secondary);font-size:12px;white-space:nowrap;flex:none}.status-dot{width:6px;height:6px;background:var(--positive);border-radius:50%;flex:none}
    /* Remove the hosting-only Deploy control from the product surface; retain Streamlit's sidebar toggle. */
    [data-testid="stDeployButton"]{display:none!important}[data-testid="stHeader"]{background:transparent;height:2.75rem}[data-testid="stToolbar"]{right:12px!important}
    .app-header{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:12px 0 18px;margin-bottom:18px;border-bottom:1px solid var(--border);min-width:0}.app-header>div:first-child{min-width:0}.app-header h1{font-size:28px!important;font-weight:600!important;line-height:1.2;margin:0 0 7px;letter-spacing:-.6px}.app-header p{font-size:13px;color:var(--secondary);margin:0}
    h2{font-size:20px!important;font-weight:600!important}h3{font-size:16px!important;font-weight:600!important}.section-heading{font-size:16px;font-weight:600;margin:0 0 8px}.section-copy{font-size:13px;color:var(--secondary)!important;line-height:1.5;margin:0 0 16px}.metric-note{font-size:12px;color:var(--secondary)}
    [data-testid="stMetric"]{padding:14px 14px 12px;background:var(--surface);border:1px solid var(--border);border-radius:6px}[data-testid="stMetricLabel"]{color:var(--secondary);font-size:12px}[data-testid="stMetricValue"]{font-size:24px;color:var(--text)}
    [data-testid="stColumn"]{min-width:0}[data-testid="stColumn"]:has([data-testid="stTextArea"]),[data-testid="stColumn"]:has(.result-empty),[data-testid="stColumn"]:has(.result-card){background:transparent;border:0;border-radius:0;padding:0;box-sizing:border-box}
    [data-testid="stHorizontalBlock"]:has([data-testid="stTextArea"]){background:var(--surface);border:1px solid var(--border);border-radius:7px;padding:20px;gap:22px;align-items:stretch}
    [data-testid="stHorizontalBlock"]:has([data-testid="stTextArea"]) [data-testid="stColumn"]:first-child{padding-right:20px;border-right:1px solid var(--border)}
    [data-testid="stHorizontalBlock"]:has([data-testid="stTextArea"]) [data-testid="stColumn"]:last-child{padding-left:2px}
    .panel{background:var(--surface);border:1px solid var(--border);border-radius:7px;padding:18px}.empty-state{min-height:170px;display:flex;flex-direction:column;justify-content:center;background:#1b1b1b;border:1px dashed #383838;border-radius:7px;padding:22px}.empty-state .section-heading{margin-top:8px}.result-empty{height:100%;min-height:284px}
    [data-testid="stTextArea"] label,[data-testid="stFileUploader"] label{font-size:13px;font-weight:600;color:var(--text)}[data-testid="stTextArea"] textarea{background:var(--input);border:1px solid var(--border);border-radius:5px;color:var(--text);font-size:13px;line-height:1.55;padding:12px}[data-testid="stTextArea"] textarea:focus{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent)}[data-testid="stTextArea"] textarea::placeholder{color:var(--muted)}
    .character-count{color:var(--muted);font-size:12px;text-align:right;margin-top:-8px;margin-bottom:8px}div[data-testid="stButton"] button{min-height:34px;border:1px solid var(--border);border-radius:5px;background:transparent;color:var(--text);font-size:13px;font-weight:500}div[data-testid="stButton"] button:hover{border-color:#555;background:#242424}div[data-testid="stButton"] button:focus-visible{outline:2px solid var(--hover);outline-offset:2px}div[data-testid="stButton"] button[kind="primary"]{background:var(--accent);border-color:var(--accent);color:#17120d;font-weight:600}div[data-testid="stButton"] button[kind="primary"]:hover{background:var(--hover);border-color:var(--hover)}
    [data-testid="stHorizontalBlock"]{gap:12px}.result-card{height:100%;box-sizing:border-box;background:transparent;border:0;border-left:3px solid var(--result-border);border-radius:0;padding:10px 0 10px 18px}.result-label{font-size:12px;color:var(--secondary)}.result-title{font-size:24px;font-weight:600;margin:8px 0}.result-description{font-size:13px;color:var(--secondary)!important;margin:0 0 18px}.result-stats{display:grid;grid-template-columns:1fr 1fr;gap:10px}.result-stat{background:#222;border:0;border-radius:4px;padding:11px;font-size:12px;color:var(--secondary)}.result-stat strong{display:block;color:var(--text);font-size:18px;margin-top:5px}.score-track{height:6px;background:var(--border);border-radius:4px;margin-top:15px;overflow:hidden}.score-fill{height:100%;background:var(--result-border)}
    .distribution-row{margin:14px 0}.distribution-label{display:flex;justify-content:space-between;color:var(--text);font-size:13px;margin-bottom:7px}.distribution-track{height:6px;background:var(--border);border-radius:4px;overflow:hidden}.distribution-track div{height:100%}.history-card{background:var(--surface);border:0;border-top:1px solid var(--border);border-radius:0;margin:0;padding:14px 0}.history-topline{display:flex;justify-content:space-between}.history-review{font-size:13px;color:var(--secondary);line-height:1.5;margin-top:8px}[data-testid="stDataFrame"]{border:1px solid var(--border);border-radius:6px}[data-testid="stExpander"]{background:var(--surface);border:1px solid var(--border);border-radius:6px}[data-testid="stAlert"]{border-radius:6px}
    @media(max-width:1000px){[data-testid="stMainBlockContainer"]{padding-inline:22px}[data-testid="stSidebar"]{width:210px!important}.app-header{gap:12px}}
    @media(max-width:760px){[data-testid="stMainBlockContainer"]{padding:20px 16px 32px}.app-header{align-items:flex-start}.app-header .model-status{white-space:normal}.result-stats{grid-template-columns:1fr 1fr}[data-testid="stHorizontalBlock"]:has([data-testid="stTextArea"]){padding:16px;gap:12px}[data-testid="stHorizontalBlock"]:has([data-testid="stTextArea"]) [data-testid="stColumn"]:first-child{padding-right:0;border-right:0;border-bottom:1px solid var(--border);padding-bottom:16px}}
    @media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;transition-duration:.01ms!important}}
    </style>""", unsafe_allow_html=True)


def render_sentiment_result(label: str, score: float, confidence: float) -> None:
    if label not in SENTIMENT_STYLES:
        raise ValueError(f"Unsupported sentiment label: {label}")
    if any(not math.isfinite(value) or not 0 <= value <= 1 for value in (score, confidence)):
        raise ValueError("Prediction score and confidence must be between 0 and 1.")
    style = SENTIMENT_STYLES[label]
    safe_label = escape(label)
    st.markdown(f'''<div class="result-card" style="--result-border:{style['border']}">
    <div class="result-label">Prediction</div><div class="result-title">{safe_label}</div>
    <p class="result-description">{style['description']}</p><div class="result-stats">
    <div class="result-stat">Positive-class score<strong>{score:.1%}</strong></div>
    <div class="result-stat">Confidence<strong>{confidence:.1%}</strong></div></div>
    <div class="score-track" role="progressbar" aria-label="Positive-class score" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{score*100:.1f}"><div class="score-fill" style="width:{score*100:.1f}%"></div></div></div>''', unsafe_allow_html=True)
    if label == "Neutral":
        st.caption("Neutral is threshold-derived; it is not a separately trained class.")


def render_metric_cards(cards: list[tuple[str, str, str]]) -> None:
    columns = st.columns(len(cards), gap="small")
    for column, (label, value, note) in zip(columns, cards):
        with column:
            st.metric(label=label, value=value)
            st.caption(note)


def render_model_info() -> None:
    render_metric_cards([
        ("Model", "Logistic Regression", "Saved binary classifier"),
        ("Features", "TF-IDF", "Unigrams and bigrams"),
        ("Dataset", "IMDb", "50,000 labeled reviews"),
        ("Training reviews", "39,665", "Training split"),
        ("Test reviews", "9,917", "Held-out split"),
        ("Accuracy", "90.51%", "Held-out evaluation"),
    ])
    st.markdown('''<div class="panel"><div class="section-heading">How sentiment is assigned</div>
    <p class="section-copy">Review text is cleaned with the project's shared preprocessing, transformed by TF-IDF using unigrams and bigrams, then scored by the saved Logistic Regression model trained on IMDb reviews. Positive-class probability above 0.60 is Positive; below 0.40 is Negative; 0.40–0.60 is Neutral. Neutral is derived through thresholds, not a separately trained class.</p></div>''', unsafe_allow_html=True)
