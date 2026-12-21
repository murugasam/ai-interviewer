import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from auth_ui import brand, configure_auth_page
from utils.auth_service import create_user


configure_auth_page("Create account")
brand()

st.markdown("## Create account")
st.caption("Use this account to access AI Interviewer.")

with st.form("signup_form"):
    name = st.text_input("Name")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    confirm_password = st.text_input("Confirm password", type="password")
    submitted = st.form_submit_button(
        "Create account", type="primary", use_container_width=True
    )

if submitted:
    if password != confirm_password:
        st.error("Passwords do not match.")
    else:
        created, message = create_user(name, email, password)
        if not created:
            st.error(message)
        else:
            st.success("Account created. Please login.")
            st.switch_page("pages/login.py")

c1, c2 = st.columns(2)
with c1:
    if st.button("Login", use_container_width=True):
        st.switch_page("pages/login.py")
with c2:
    if st.button("Back to website", use_container_width=True):
        st.switch_page("app.py")
