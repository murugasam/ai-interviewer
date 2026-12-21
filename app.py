import streamlit as st
from landing_page import render_landing
from theme import apply_theme


st.set_page_config(
    page_title="AI Interviewer",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_theme(show_toggle=True)

st.markdown(
    """
    <style>
    [data-testid="stHeader"] { display: none !important; }
    [data-testid="stSidebar"] { display: none !important; }
    [data-testid="stToolbar"] { display: none !important; }
    [data-testid="stAppViewContainer"] { background: #f7f8fc; }
    [data-testid="stMainBlockContainer"] {
        max-width: none !important;
        width: 100% !important;
        padding: 0 !important;
        margin: 0 !important;
    }
    [data-testid="stAppViewBlockContainer"] {
        padding: 0 !important;
    }
    [data-testid="stVerticalBlock"] { gap: 0 !important; }
    [data-testid="stIFrame"] { width: 100vw !important; }
    [data-testid="stIFrame"] iframe { width: 100% !important; }
    footer { display: none !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.html(
    render_landing(),
    unsafe_allow_javascript=True,
)
