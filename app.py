import streamlit as st
from landing_page import render_landing


st.set_page_config(
    page_title="AI Interviewer — Practice with purpose",
    page_icon=":material/psychology:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.html(
    """
    <style>
    [data-testid="stHeader"],
    [data-testid="stSidebar"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    [data-testid="stBottom"],
    [data-testid="stBottomBlockContainer"] {
        display: none !important;
        height: 0 !important;
        min-height: 0 !important;
    }
    html, body,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: #FFFFFF !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow-x: clip !important;
    }
    [data-testid="stMainBlockContainer"],
    [data-testid="stAppViewBlockContainer"],
    .block-container {
        max-width: none !important;
        width: 100% !important;
        padding: 0 !important;
        margin: 0 !important;
    }
    [data-testid="stVerticalBlock"],
    [data-testid="stElementContainer"],
    [data-testid="stHtml"] {
        gap: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        width: 100% !important;
        border: none !important;
    }
    </style>
    """
)

st.html(
    render_landing(),
    unsafe_allow_javascript=True,
)
