import streamlit as st
from theme import apply_theme


def configure_auth_page(title: str) -> None:
    st.set_page_config(
        page_title=f"{title} | AI Interviewer",
        page_icon=":material/psychology:",
        layout="centered",
        initial_sidebar_state="collapsed",
    )
    apply_theme(show_toggle=False)
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"],
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"] {
            display: none !important;
        }
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background: #F7F9FE !important;
            color: #111827 !important;
            font-family: Inter, ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }
        .block-container {
            max-width: 960px !important;
            padding-top: 2.8rem !important;
            padding-bottom: 2.8rem !important;
        }
        [data-testid="stForm"] {
            border: 2px solid #2457D6 !important;
            border-radius: 20px !important;
            background: #FFFFFF !important;
            box-shadow: 0 20px 55px rgba(36, 87, 214, 0.12) !important;
            padding: 28px !important;
        }
        [data-testid="stTextInput"] input {
            min-height: 46px;
            border: 1.5px solid #DCE3EF !important;
            border-radius: 10px !important;
            background: #F7F9FE !important;
            color: #111827 !important;
        }
        [data-testid="stTextInput"] input:focus {
            border-color: #2457D6 !important;
            background: #FFFFFF !important;
        }
        [data-testid="stButton"] button,
        [data-testid="stFormSubmitButton"] button {
            min-height: 44px;
            border-radius: 10px !important;
            font-weight: 700 !important;
        }
        [data-testid="stButton"] button[kind="primary"],
        [data-testid="stFormSubmitButton"] button[kind="primary"],
        [data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"] {
            background: #2457D6 !important;
            border-color: #1946B8 !important;
            color: #FFFFFF !important;
            box-shadow: 0 8px 20px rgba(36, 87, 214, 0.24);
        }
        [data-testid="stButton"] button[kind="primary"] *,
        [data-testid="stFormSubmitButton"] button[kind="primary"] *,
        [data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"] * {
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
        }
        [data-testid="stButton"] button[kind="primary"]:hover,
        [data-testid="stFormSubmitButton"] button[kind="primary"]:hover,
        [data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"]:hover {
            background: #1946B8 !important;
            border-color: #1946B8 !important;
            color: #FFFFFF !important;
        }
        @media (max-width: 640px) {
            .block-container {
                padding: 1.4rem 0.9rem 2rem !important;
            }
            [data-testid="stForm"],
            .auth-demo-card {
                padding: 20px !important;
                border-radius: 16px !important;
            }
        }
        [data-testid="stButton"] button[kind="secondary"] {
            background: #FFFFFF !important;
            border: 1.5px solid #2457D6 !important;
            color: #2457D6 !important;
        }
        h1, h2, h3 {
            color: #111827 !important;
            letter-spacing: -0.03em;
        }
        .auth-brand {
            display: flex;
            align-items: center;
            gap: 11px;
            color: #111827;
            font-weight: 800;
            font-size: 16px;
            letter-spacing: -0.02em;
            margin-bottom: 22px;
        }
        .auth-brand .auth-mark,
        [data-testid="stMarkdownContainer"] .auth-brand .auth-mark,
        [data-testid="stMarkdownContainer"] span.auth-mark {
            width: 38px;
            height: 38px;
            border-radius: 11px;
            display: grid;
            place-items: center;
            background: #111827 !important;
            color: #FFFFFF !important;
            font-size: 14px;
            font-weight: 800;
            box-shadow: 0 6px 16px rgba(17, 24, 39, 0.16);
        }
        .auth-demo-card {
            border: 2px solid #2457D6;
            border-radius: 20px;
            background: #FFFFFF;
            padding: 30px 28px;
            box-shadow: 0 20px 55px rgba(36, 87, 214, 0.12);
            margin-bottom: 14px;
        }
        .auth-eyebrow {
            color: #2457D6;
            font-weight: 750;
            font-size: 11px;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            margin-bottom: 6px;
        }
        .auth-demo-card h2 {
            margin: 0 0 10px;
            font-size: 24px;
            font-weight: 800;
            color: #111827;
        }
        .auth-demo-card p {
            color: #475467;
            line-height: 1.65;
            margin: 0 0 14px;
            font-size: 14.5px;
        }
        .auth-perk {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 13.5px;
            color: #111827;
            font-weight: 600;
            margin: 8px 0;
        }
        .auth-perk span {
            color: #2457D6;
            font-weight: 800;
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
