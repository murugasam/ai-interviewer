import streamlit as st


def configure_auth_page(title: str) -> None:
    st.set_page_config(
        page_title=f"{title} | AI Interviewer",
        page_icon="AI",
        layout="centered",
        initial_sidebar_state="collapsed",
    )
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"], [data-testid="stHeader"], [data-testid="stToolbar"] {
            display: none !important;
        }
        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at 15% 12%, rgba(53,104,232,.16), transparent 30%),
                radial-gradient(circle at 85% 85%, rgba(102,160,255,.12), transparent 28%),
                #f7f8fc;
        }
        .block-container {
            max-width: 1040px !important;
            padding-top: 2.5rem !important;
            padding-bottom: 2.5rem !important;
        }
        [data-testid="stForm"] {
            border: 2px solid #8aaaf5;
            border-radius: 22px;
            background: white;
            box-shadow: 0 22px 70px rgba(35,73,150,.14);
            padding: 30px;
        }
        [data-testid="stTextInput"] input {
            min-height: 48px;
            border: 1px solid #bcc8de;
            border-radius: 11px;
        }
        [data-testid="stButton"] button {
            min-height: 46px;
            border-radius: 11px;
            border: 2px solid #3568e8;
            font-weight: 750;
        }
        [data-testid="stButton"] button[kind="primary"] {
            background: #3568e8;
            color: white;
        }
        h1 { color: #15171d; letter-spacing: -.04em; }
        .auth-brand {
            display: flex; align-items: center; gap: 10px;
            color: #15171d; font-weight: 800; margin-bottom: 18px;
        }
        .auth-mark {
            width: 38px; height: 38px; border-radius: 11px;
            display: grid; place-items: center;
            background: #3568e8; color: white;
        }
        .auth-demo {
            text-align: center; color: #545b69; margin-top: 18px;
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
