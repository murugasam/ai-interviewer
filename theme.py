from pathlib import Path

import streamlit as st


THEME_CSS = (Path(__file__).parent / "theme.css").read_text(encoding="utf-8")


def resolve_theme() -> str:
    query_theme = st.query_params.get("theme")
    if query_theme in ("light", "dark"):
        st.session_state.theme = query_theme
    if st.session_state.get("theme") not in ("light", "dark"):
        st.session_state.theme = "light"
    return st.session_state.theme


def apply_theme(show_toggle: bool = True) -> str:
    theme = resolve_theme()

    if show_toggle:
        label = "Dark theme" if theme == "light" else "Light theme"
        if st.button(label, key=f"theme_toggle_{st.session_state.get('page_key', 'page')}", width="stretch"):
            theme = "dark" if theme == "light" else "light"
            st.session_state.theme = theme
            st.query_params["theme"] = theme
            st.rerun()

    dark_overrides = """
        :root {
            --primary-color: #3975FF;
            --primary-hover: #5B8BFF;
            --background-color: #090D18;
            --secondary-background: #101827;
            --card-background: #121C2E;
            --text-primary: #F8FAFC;
            --text-secondary: #A0AEC0;
            --muted-text: #8492A6;
            --border-color: #25334A;
            --input-background: #101827;
            --input-text: #F8FAFC;
            --placeholder: #8492A6;
            --subtle-blue: #142448;
            --disabled-background: #182235;
        }
    """ if theme == "dark" else ""

    st.markdown(
        f"""
        <style data-ai-theme="{theme}">
        {THEME_CSS}
        {dark_overrides}
        :root {{ color-scheme: {"dark" if theme == "dark" else "light"}; }}
        [data-testid="stAppViewContainer"] {{
            background: {"#090D18" if theme == "dark" else "#FFFFFF"} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    return theme
