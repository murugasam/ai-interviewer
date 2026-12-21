import sys
import uuid
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from auth_ui import brand, configure_auth_page
from utils.auth_service import authenticate


configure_auth_page("Login")
brand()

if st.session_state.get("demo_limit_message"):
    st.error(st.session_state.demo_limit_message)

left, right = st.columns([1.05, 0.95], gap="large")
with left:
    st.markdown("## Welcome back")
    st.caption("Sign in to continue your interview practice.")
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", type="primary", use_container_width=True)

    if submitted:
        user = authenticate(email, password)
        if not user:
            st.error("Email or password is incorrect.")
        else:
            st.session_state.auth_user = user
            st.success("Login successful.")
            st.switch_page("pages/dashboard.py")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Create account", use_container_width=True):
            st.switch_page("pages/signup.py")
    with c2:
        if st.button("Back to website", use_container_width=True):
            st.switch_page("app.py")

with right:
    st.markdown(
        """
        <div style="height:100%;border:2px solid var(--border-color);border-radius:22px;
        background:var(--card-background);padding:34px;box-shadow:0 22px 70px rgba(35,73,150,.14);">
        <h2 style="color:var(--text-primary);margin-top:0;">Try it instantly</h2>
        <p style="color:var(--text-secondary);line-height:1.65;">
        Explore the full interview workflow without creating an account.
        Demo access is limited to five uses.
        </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Try Demo", type="primary", use_container_width=True):
        st.switch_page(
            "pages/dashboard.py",
            query_params={"demo": "1", "entry": uuid.uuid4().hex},
        )
