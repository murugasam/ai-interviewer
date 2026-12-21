import sys
import uuid
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from auth_ui import brand, configure_auth_page
from utils.auth_service import (
    DEMO_LIMIT,
    authenticate,
    google_auth_provider,
    st_user_profile,
)


configure_auth_page("Login")
brand()

# If user returned from Google OAuth, sync session and enter dashboard.
google_user = st_user_profile(st.user)
if google_user:
    st.session_state.pop("demo_limit_message", None)
    st.session_state.auth_user = google_user
    st.switch_page("pages/dashboard.py")

if st.session_state.get("demo_limit_message"):
    st.error(st.session_state.demo_limit_message, icon=":material/error:")

left, right = st.columns([1.05, 0.95], gap="large")
with left:
    st.markdown("## Welcome back")
    st.caption("Sign in to continue your personalized interview practice.")
    with st.form("login_form"):
        email = st.text_input("Email", placeholder="you@example.com")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        submitted = st.form_submit_button(
            "Login",
            type="primary",
            width="stretch",
        )

    if submitted:
        user = authenticate(email, password)
        if not user:
            st.error("Email or password is incorrect.", icon=":material/error:")
        else:
            st.session_state.pop("demo_limit_message", None)
            st.session_state.auth_user = user
            st.switch_page("pages/dashboard.py")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Create account", icon=":material/person_add:", width="stretch"):
            st.switch_page("pages/signup.py")
    with c2:
        if st.button("Back to website", icon=":material/home:", width="stretch"):
            st.switch_page("app.py")

    st.markdown(
        "<div style='display:flex;align-items:center;gap:10px;margin:10px 0 8px;"
        "color:#667085;font-size:12px;font-weight:600;'>"
        "<span style='flex:1;height:1px;background:#DCE3EF;'></span>"
        "<span>OR</span>"
        "<span style='flex:1;height:1px;background:#DCE3EF;'></span>"
        "</div>",
        unsafe_allow_html=True,
    )

    if st.button(
        "Continue with Gmail",
        icon=":material/mail:",
        type="secondary",
        width="stretch",
        key="login_gmail_btn",
    ):
        provider = google_auth_provider(st.secrets)
        if provider is None:
            st.info(
                "To enable **Continue with Gmail**, copy `.streamlit/secrets.toml.example` "
                "to `.streamlit/secrets.toml`, add your Google OAuth credentials, and install "
                "`streamlit[auth]`.",
                icon=":material/info:",
            )
        else:
            try:
                if provider:
                    st.login(provider)
                else:
                    st.login()
            except Exception as exc:
                st.error(f"Could not start Gmail sign-in: {exc}", icon=":material/error:")

with right:
    st.markdown(
        f"""
        <div class="auth-demo-card">
          <div class="auth-eyebrow">Instant access</div>
          <h2>Try it right away</h2>
          <p>
            Explore the full resume-based interview workflow without creating an account.
            Demo access includes up to {DEMO_LIMIT} sessions.
          </p>
          <div class="auth-perk"><span>✓</span> Resume-aware follow-up questions</div>
          <div class="auth-perk"><span>✓</span> Text or AI video avatar mode</div>
          <div class="auth-perk"><span>✓</span> Actionable scorecard and tips</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Try demo", icon=":material/arrow_forward:", type="primary", width="stretch"):
        st.switch_page(
            "pages/dashboard.py",
            query_params={"demo": "1", "entry": uuid.uuid4().hex},
        )
