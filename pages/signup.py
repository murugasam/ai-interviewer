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
st.caption("Save your access to AI Interviewer and start practicing with purpose.")

with st.form("signup_form"):
    name = st.text_input("Full name", placeholder="Your name")
    email = st.text_input("Email", placeholder="you@example.com")
    password = st.text_input("Password", type="password", placeholder="At least 8 characters")
    confirm_password = st.text_input("Confirm password", type="password", placeholder="Re-enter password")
    submitted = st.form_submit_button(
        "Create account",
        type="primary",
        width="stretch",
    )

if submitted:
    if password != confirm_password:
        st.error("Passwords do not match.", icon=":material/error:")
    else:
        created, message = create_user(name, email, password)
        if not created:
            st.error(message, icon=":material/error:")
        else:
            st.success("Account created. Please login.", icon=":material/check_circle:")
            st.switch_page("pages/login.py")

c1, c2 = st.columns(2)
with c1:
    if st.button("Login", icon=":material/login:", width="stretch"):
        st.switch_page("pages/login.py")
with c2:
    if st.button("Back to website", icon=":material/home:", width="stretch"):
        st.switch_page("app.py")
