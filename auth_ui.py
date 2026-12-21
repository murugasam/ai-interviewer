import streamlit as st
from theme import apply_theme


def configure_auth_page(title: str) -> None:
    st.set_page_config(
        page_title=f"{title} | AI Interviewer",
        page_icon="AI",
        layout="centered",
        initial_sidebar_state="collapsed",
    )
    apply_theme(show_toggle=False)
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"], [data-testid="stHeader"], [data-testid="stToolbar"] {
            display: none !important;
        }
        [data-testid="stAppViewContainer"] {
            background: var(--background-color) !important;
        }
        .block-container {
            max-width: 820px !important;
            width: 50% !important;
            min-width: 620px;
            margin: 0 auto !important;
            padding-top: 2.5rem !important;
            padding-bottom: 2.5rem !important;
        }
        .auth-brand {
            font-family: Inter, ui-sans-serif, system-ui, sans-serif;
        }
        @media (max-width: 900px) {
            .block-container {
                width: 100% !important;
                min-width: 0;
                padding-left: 18px !important;
                padding-right: 18px !important;
            }
        }
        [data-testid="stForm"] {
            border: 2px solid var(--border-color);
            border-radius: 22px;
            background: var(--card-background);
            box-shadow: 0 18px 55px rgba(36,87,214,.12) !important;
            padding: 30px;
        }
        [data-testid="stTextInput"] input {
            min-height: 48px;
            border: 1px solid var(--border-color);
            border-radius: 11px;
        }
        [data-testid="stButton"] button {
            min-height: 46px;
            border-radius: 11px;
            border: 2px solid var(--primary-color);
            font-weight: 750;
        }
        [data-testid="stButton"] button[kind="primary"] {
            background: var(--primary-color);
            color: white;
        }
        h1 { color: var(--text-primary); letter-spacing: -.04em; }
        .auth-brand {
            display: flex; align-items: center; gap: 10px;
            color: var(--text-primary); font-weight: 800; margin-bottom: 18px;
        }
        .auth-mark {
            width: 38px; height: 38px; border-radius: 11px;
            display: grid; place-items: center;
            background: var(--primary-color); color: white;
        }
        .auth-demo {
            text-align: center; color: var(--text-secondary); margin-top: 18px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def brand() -> None:
    st.markdown(
        '<div class="auth-brand"><span class="auth-mark">AI</span>'
        '<span>AI Interviewer</span></div>',
        unsafe_allow_html=True,
    )
