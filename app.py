import streamlit as st
import streamlit.components.v1 as components
from landing_page import render_landing


st.set_page_config(
    page_title="AI Interviewer",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="collapsed",
)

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

landing_component = components.declare_component(
    "ai_interviewer_landing",
    path="landing_component",
)

route = landing_component(
    html=render_landing(),
    default=None,
    key="ai_interviewer_landing",
)

if route:
    if route.startswith("/dashboard"):
        import uuid

        st.switch_page(
            "pages/dashboard.py",
            query_params={"demo": "1", "entry": uuid.uuid4().hex},
        )
    elif route == "/login":
        st.switch_page("pages/login.py")
    elif route == "/signup":
        st.switch_page("pages/signup.py")
