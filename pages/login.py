import sys
import uuid
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from auth_ui import brand, configure_auth_page
from utils.auth_service import DEMO_LIMIT, authenticate


configure_auth_page("Login")
brand()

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
