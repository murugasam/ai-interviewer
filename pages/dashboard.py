import os
import uuid
import base64
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from utils.llm_service import GroqService
from utils.resume_parser import parse_resume, resume_too_short
from utils.auth_service import DEMO_LIMIT, consume_demo


def varsha_avatar() -> str:
    avatar_path = Path(__file__).resolve().parents[1] / "assets" / "varsha-avatar.svg"
    encoded = base64.b64encode(avatar_path.read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


VARSHA_AVATAR = varsha_avatar()


def assistant_chat_message():
    return st.chat_message("assistant", avatar=VARSHA_AVATAR)


def show_typing_indicator(seconds: float = 1.2) -> object:
    placeholder = st.empty()
    with placeholder.container():
        st.markdown(
            "<div class='varsha-typing'><strong>Varsha</strong> is typing<span>...</span></div>",
            unsafe_allow_html=True,
        )
    time.sleep(seconds)
    placeholder.empty()
    return placeholder


def _demo_usage_key() -> str:
    try:
        headers = st.context.headers
        forwarded = headers.get("X-Forwarded-For") or headers.get("x-forwarded-for")
        if forwarded:
            return f"ip:{forwarded.split(',')[0].strip()}"
        remote = headers.get("X-Real-IP") or headers.get("x-real-ip")
        if remote:
            return f"ip:{remote}"
    except Exception:
        pass
    if "demo_usage_key" not in st.session_state:
        st.session_state.demo_usage_key = f"session:{uuid.uuid4().hex}"
    return st.session_state.demo_usage_key


demo_requested = st.query_params.get("demo") == "1"
authenticated = bool(st.session_state.get("auth_user"))

if not authenticated:
    if demo_requested:
        demo_entry = st.query_params.get("entry") or "1"
        if st.session_state.get("demo_last_entry") != demo_entry:
            allowed, used = consume_demo(_demo_usage_key())
            if not allowed:
                st.session_state.demo_limit_message = (
                    f"Demo access is limited to {DEMO_LIMIT} uses."
                )
                st.switch_page("pages/login.py")
            st.session_state.demo_last_entry = demo_entry
            st.session_state.demo_authorized = True
            st.session_state.demo_uses = used
        else:
            st.session_state.demo_authorized = True
    elif not st.session_state.get("demo_authorized"):
        st.switch_page("pages/login.py")


# Load API keys and any supported local environment values from .env.
load_dotenv()

# Configure the browser tab and use a centered, narrow page layout.
st.set_page_config(page_title="AI Interviewer", page_icon=VARSHA_AVATAR, layout="wide", initial_sidebar_state="collapsed")

dashboard_theme = Path(__file__).resolve().parents[1] / "dashboard_theme.css"
st.markdown(f"<style>{dashboard_theme.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

st.markdown(
    """
    <div class="dashboard-topbar">
      <div class="dashboard-brand">
        <span class="dashboard-brand-mark">AI</span>
        <span>AI Interviewer</span>
      </div>
      <div class="dashboard-account">
        <a href="/login" target="_top">Login</a>
        <a href="/signup" target="_top">Sign up</a>
        <a class="primary" href="/" target="_top">Website</a>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Layout CSS: Streamlit renders these rules inside browser <div> containers.
# .block-container controls the portrait-width content area.
# [data-testid="stChatMessage"] keeps chat bubbles inside that width.
# [data-testid="stChatInput"] keeps the chat composer aligned with the page.
# [data-testid="stAppViewContainer"] is the overall app background.
st.markdown(
    """
    <style>
    /* Main Streamlit content column; 540px gives a portrait/chat-app feel. */
    .block-container {
        max-width: 540px;
        padding-top: 1.25rem;
        padding-bottom: 1.25rem;
    }
    /* Individual user/assistant chat-message rows. */
    [data-testid="stChatMessage"] {
        max-width: 100%;
    }
    /* Bottom chat-text composer. */
    [data-testid="stChatInput"] {
        max-width: 540px;
    }
    h1 {
        font-size: 2rem !important;
        line-height: 1.15;
    }
    [data-testid="stButton"] button {
        border-radius: 10px;
        min-height: 42px;
    }
    [data-testid="stTextInput"] input,
    [data-testid="stFileUploader"],
    [data-testid="stTextArea"] textarea {
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# Initialize temporary browser-session state. Streamlit reruns the script after
# interactions, so session_state preserves progress across those reruns.
def init_state() -> None:
    defaults = {
        "stage": "onboarding",
        "messages": [],
        "onboarding_messages": [],
        "onboarding_step": "greeting",
        "question_count": 0,
        "interview_complete": False,
        "resume_text": "",
        "resume_summary": "",
        "candidate_name": "",
        "target_role": "",
        "candidate_self_intro": "",
        "mode": "Text Interview",
        "max_questions": 50,
        "video_transcript": "",
        "interview_error": "",
        "avatar_session": None,
        "avatar_error": "",
        "avatar_id": "",
        "agent_id": "",
        "pending_typing": True,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# Read Streamlit's optional secrets configuration. Missing secrets are treated
# as unavailable rather than as an application crash.
def get_secret(name: str):
    try:
        return st.secrets.get(name)
    except Exception:
        return None


# Check whether a Groq key is available in either local environment or secrets.
def groq_configured() -> bool:
    return bool(os.getenv("GROQ_API_KEY") or get_secret("GROQ_API_KEY"))


# Create a Groq service only when a key is available.
def make_llm() -> GroqService:
    api_key = os.getenv("GROQ_API_KEY") or get_secret("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")
    return GroqService(api_key=api_key)


def get_env_or_secret(name: str):
    return os.getenv(name) or get_secret(name)


def find_avatar_embed_url(session):
    if not isinstance(session, dict):
        return None

    preferred_keys = (
        "embed_url",
        "room_url",
        "iframe_url",
        "client_url",
        "join_url",
        "meeting_url",
        "url",
    )
    for key in preferred_keys:
        value = session.get(key)
        if isinstance(value, str) and value.startswith(("http://", "https://")):
            return value

    for container_key in ("room", "data", "session", "connection"):
        container = session.get(container_key)
        if isinstance(container, dict):
            url = find_avatar_embed_url(container)
            if url:
                return url
    return None


def configured_avatar_embed_url():
    """Use a provider-supplied URL, or the documented Bey agent iframe URL."""
    configured_url = get_env_or_secret("BEYOND_PRESENCE_EMBED_URL")
    if configured_url:
        return configured_url
    agent_id = (
        st.session_state.agent_id.strip()
        or get_env_or_secret("BEYOND_PRESENCE_AGENT_ID")
        or ""
    )
    return f"https://bey.chat/{agent_id}" if agent_id else None


def make_avatar_session():
    if st.session_state.avatar_session:
        return st.session_state.avatar_session

    if st.session_state.avatar_error:
        return None

    try:
        from utils.avatar_service import create_avatar_session

        api_key = get_env_or_secret("BEYOND_PRESENCE_API_KEY")
        if not api_key:
            raise RuntimeError("BEYOND_PRESENCE_API_KEY is not configured.")
        agent_id = (
            st.session_state.agent_id.strip()
            or get_env_or_secret("BEYOND_PRESENCE_AGENT_ID")
            or ""
        )
        avatar_id = (
            st.session_state.avatar_id.strip()
            or get_env_or_secret("BEYOND_PRESENCE_AVATAR_ID")
            or ""
        )
        if not agent_id and not avatar_id:
            raise RuntimeError(
                "Enter an Agent ID or Avatar ID in the Video Interview setup "
                "or configure it in `.env`."
            )

        llm = make_llm()
        system_prompt = llm.avatar_system_prompt(
            name=st.session_state.candidate_name,
            role=st.session_state.target_role,
            resume_summary=st.session_state.resume_summary,
            max_questions=st.session_state.max_questions,
            candidate_self_intro=st.session_state.candidate_self_intro,
        )
        session = create_avatar_session(
            api_key=api_key,
            system_prompt=system_prompt,
            agent_id=agent_id,
            avatar_id=avatar_id,
        )
        st.session_state.avatar_session = session
        return session
    except Exception as exc:
        st.session_state.avatar_error = str(exc)
        return None


# Clear interview data and return to onboarding for a fresh session.
def reset_interview() -> None:
    st.session_state.stage = "onboarding"
    st.session_state.messages = []
    st.session_state.onboarding_messages = []
    st.session_state.onboarding_step = "greeting"
    st.session_state.candidate_name = ""
    st.session_state.target_role = ""
    st.session_state.candidate_self_intro = ""
    st.session_state.mode = "Text Interview"
    st.session_state.max_questions = 50
    st.session_state.question_count = 0
    st.session_state.interview_complete = False
    st.session_state.resume_text = ""
    st.session_state.resume_summary = ""
    st.session_state.video_transcript = ""
    st.session_state.interview_error = ""
    st.session_state.avatar_session = None
    st.session_state.avatar_error = ""
    st.session_state.avatar_id = ""
    st.session_state.agent_id = ""
    st.session_state.pending_typing = True


init_state()

# Header shown across all stages.
st.title("AI Interviewer")
st.caption("Practice a personalized, resume-aware interview.")

# Warn once if Groq is not configured.
if not groq_configured():
    st.warning("Add GROQ_API_KEY to `.env` or Streamlit secrets to enable AI features.")

# ONBOARDING CHAT: name and role are collected through chat. Resume upload is
# kept inside this same chatbot instead of moving to a separate setup screen.
if st.session_state.stage == "onboarding":
    if not st.session_state.onboarding_messages:
        st.session_state.onboarding_messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! I'm Varsha, your interviewer."
                ),
            }
        ]

    pending_typing = st.session_state.pending_typing
    last_index = len(st.session_state.onboarding_messages) - 1
    for index, message in enumerate(st.session_state.onboarding_messages):
        if message["role"] == "assistant":
            if pending_typing and index == last_index:
                show_typing_indicator()
                st.session_state.pending_typing = False
            with assistant_chat_message():
                st.markdown(message["content"])
        else:
            with st.chat_message("user"):
                st.markdown(message["content"])

    if st.session_state.onboarding_step in (
        "greeting",
        "name",
        "role",
        "self_intro",
    ):
        answer = st.chat_input(
            "Type your answer",
            key=f"onboarding_{st.session_state.onboarding_step}",
        )
        if answer:
            st.session_state.onboarding_messages.append(
                {"role": "user", "content": answer}
            )
            st.session_state.pending_typing = True
            if st.session_state.onboarding_step == "greeting":
                st.session_state.onboarding_step = "name"
                st.session_state.onboarding_messages.append(
                    {
                        "role": "assistant",
                        "content": "What should I call you?",
                    }
                )
            elif st.session_state.onboarding_step == "name":
                st.session_state.candidate_name = answer.strip()
                st.session_state.onboarding_step = "role"
                st.session_state.onboarding_messages.append(
                    {
                        "role": "assistant",
                        "content": "What job role are you preparing to interview for?",
                    }
                )
            elif st.session_state.onboarding_step == "role":
                st.session_state.target_role = answer.strip()
                st.session_state.onboarding_step = "self_intro"
                st.session_state.onboarding_messages.append(
                    {
                        "role": "assistant",
                        "content": "Tell me about yourself.",
                    }
                )
            else:
                st.session_state.candidate_self_intro = answer.strip()
                st.session_state.onboarding_step = "resume"
                st.session_state.onboarding_messages.append(
                    {
                        "role": "assistant",
                        "content": "upload your resume.",
                    }
                )
            st.rerun()

    if st.session_state.onboarding_step == "resume":
        with assistant_chat_message():
            resume = st.file_uploader(
                "Upload your PDF or DOCX resume (maximum 20 MB)",
                type=["pdf", "docx"],
                key="chat_resume",
            )
            mode = st.radio(
                "Interview mode",
                ["Text Interview", "Video Interview"],
                horizontal=True,
                key="chat_mode",
            )
            max_questions = st.slider(
                "Number of questions",
                5,
                50,
                5,
                key="chat_questions",
            )
            if st.button("Start interview", type="primary", use_container_width=True):
                if resume is None:
                    st.error("Please upload a resume.")
                elif resume.size > 20 * 1024 * 1024:
                    st.error("Resume exceeds the 20 MB size limit.")
                elif not groq_configured():
                    st.error("GROQ_API_KEY is not configured.")
                else:
                    try:
                        resume_text = parse_resume(resume.getvalue(), resume.name)
                        if resume_too_short(resume_text):
                            st.error(
                                "No usable text was extracted. Upload a text-based "
                                "PDF or DOCX (scanned/image-only PDFs may not work)."
                            )
                            st.stop()

                        llm = make_llm()
                        profile = llm.analyze_resume(resume_text, st.session_state.target_role)
                        summary = profile.get("summary") or resume_text[:5000]

                        st.session_state.resume_text = resume_text
                        st.session_state.resume_summary = summary
                        st.session_state.mode = mode
                        st.session_state.max_questions = max_questions
                        st.session_state.messages = []
                        st.session_state.question_count = 0
                        st.session_state.interview_complete = False

                        if mode == "Text Interview":
                            greeting = llm.start_text_interview(
                                name=st.session_state.candidate_name,
                                role=st.session_state.target_role,
                                resume_summary=summary,
                                max_questions=max_questions,
                                candidate_self_intro=st.session_state.candidate_self_intro,
                            )
                            st.session_state.messages = [
                                {"role": "assistant", "content": greeting}
                            ]
                            st.session_state.question_count = (
                                min(1, max_questions) if "?" in greeting else 0
                            )
                            st.session_state.pending_typing = True
                        else:
                            st.session_state.messages = []
                            st.session_state.question_count = 0
                        st.session_state.stage = "interview"
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not prepare the interview: {exc}")

elif st.session_state.stage == "interview":
    # INTERVIEW SECTION: shared header for text and camera-assisted video modes.
    st.subheader(f"{st.session_state.mode} — {st.session_state.target_role}")

    if st.session_state.mode == "Text Interview":
        # Render the complete text conversation.
        pending_typing = st.session_state.pending_typing
        last_index = len(st.session_state.messages) - 1
        for index, message in enumerate(st.session_state.messages):
            if message["role"] == "assistant":
                if pending_typing and index == last_index:
                    show_typing_indicator()
                    st.session_state.pending_typing = False
                with assistant_chat_message():
                    st.markdown(message["content"])
            else:
                with st.chat_message("user"):
                    st.markdown(message["content"])

        if st.session_state.interview_complete:
            if st.button("View scorecard"):
                st.session_state.stage = "report"
                st.rerun()
        else:
            # Chat composer: add the answer, ask Groq for the next turn, and rerun.
            answer = st.chat_input("Your answer")
            if answer:
                st.session_state.messages.append({"role": "user", "content": answer})
                with st.chat_message("user"):
                    st.markdown(answer)
                try:
                    llm = make_llm()
                    response = llm.text_interview_turn(
                        messages=st.session_state.messages,
                        name=st.session_state.candidate_name,
                        role=st.session_state.target_role,
                        resume_summary=st.session_state.resume_summary,
                        max_questions=st.session_state.max_questions,
                        question_count=st.session_state.question_count,
                        candidate_self_intro=st.session_state.candidate_self_intro,
                    )
                    st.session_state.messages.append(
                        {"role": "assistant", "content": response["message"]}
                    )
                    st.session_state.pending_typing = True
                    st.session_state.question_count = response["question_count"]
                    st.session_state.interview_complete = response["complete"]
                    st.rerun()
                except Exception as exc:
                    st.session_state.interview_error = str(exc)
                    st.error(
                        "The interviewer could not connect to Groq. "
                        "Check your API key/model access, then try again."
                    )
                    with st.expander("Technical error details"):
                        st.code(str(exc))
                    if st.button("Go to available report"):
                        st.session_state.stage = "report"
                        st.rerun()

        if st.button("End interview"):
            st.session_state.interview_complete = True
            st.session_state.stage = "report"
            st.rerun()

    else:
        st.markdown(
            """
            <style>
            [data-testid="stAppViewContainer"] { overflow: hidden; }
            [data-testid="stAppViewContainer"] > [data-testid="stAppViewBlockContainer"] {
                height: 100dvh !important;
                width: 100vw !important;
                max-width: none !important;
            }
            [data-testid="stMainBlockContainer"],
            .main .block-container,
            .block-container {
                max-width: none !important;
                width: 100vw !important;
                height: 100dvh !important;
                padding: 0 !important;
                margin: 0 !important;
                overflow: hidden;
                display: block !important;
                position: static !important;
            }
            [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"],
            [data-testid="stAppViewBlockContainer"] [data-testid="stVerticalBlock"]:only-child {
                width: 100% !important;
                height: 100dvh !important;
                display: grid !important;
                place-items: center !important;
            }
            [data-testid="stMainBlockContainer"] [data-testid="stElementContainer"] {
                width: 100% !important;
                height: 100dvh !important;
                display: block !important;
            }
            [data-testid="stHeader"], [data-testid="stToolbar"] { display: none !important; }
            h1, h2, h3, [data-testid="stCaptionContainer"], [data-testid="stSubheader"],
            [data-testid="stAppViewBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"]:first-child {
                display: none;
            }
            [data-testid="stIFrame"] {
                position: fixed !important;
                left: 50vw !important;
                top: 50dvh !important;
                transform: translate(-50%, -50%) !important;
                width: clamp(280px, 86vw, 1180px) !important;
                height: clamp(480px, 85dvh, 660px) !important;
                min-width: 280px;
                min-height: 480px;
                max-width: 1180px;
                max-height: 660px;
                margin: 0 !important;
                z-index: 1000 !important;
            }
            [data-testid="stIFrame"] iframe {
                width: 100% !important;
                height: 100% !important;
                border: 0 !important;
            }
            [data-testid="stButton"] {
                position: fixed !important;
                left: 50% !important;
                bottom: 18px !important;
                transform: translateX(-50%) !important;
                width: auto !important;
                z-index: 1002 !important;
            }
            [data-testid="stButton"] button {
                white-space: nowrap;
                min-height: 44px;
                box-shadow: 0 4px 18px rgba(0, 0, 0, 0.35);
            }
            @media (max-width: 640px), (pointer: coarse) {
                [data-testid="stIFrame"] {
                    width: calc(100vw - 24px) !important;
                    height: calc(100dvh - 24px) !important;
                    min-height: 280px;
                    max-height: 660px;
                }
            }
            @media (orientation: landscape) and (max-height: 500px) {
                [data-testid="stIFrame"] {
                    width: calc(100vw - 16px) !important;
                    height: calc(100dvh - 16px) !important;
                    min-height: 280px;
                }
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

        avatar_url = configured_avatar_embed_url()
        if not avatar_url:
            st.error(
                "Beyond Presence embed URL is not configured. "
                "Set BEYOND_PRESENCE_EMBED_URL or BEYOND_PRESENCE_AGENT_ID."
            )
            st.stop()

        if st.button("End interview & view score", type="primary"):
            st.session_state.interview_complete = True
            st.session_state.stage = "report"
            st.rerun()

        with st.expander("Microphone check"):
            st.write(
                "The browser currently controls microphone access. If Chrome "
                "reports the microphone as blocked or denied:"
            )
            st.audio_input(
                "Grant/verify microphone access",
                key="avatar_microphone_permission",
                help=(
                    "Use this Streamlit-native microphone control to grant "
                    "microphone permission to the app before starting the avatar."
                ),
            )
            st.markdown(
                "1. Open the lock/site-control menu beside the address bar.\n"
                "2. Set Microphone and Camera to Allow, then reload.\n"
                "3. In Chrome → Privacy and security → Site settings → "
                "Microphone, remove `http://localhost:8501` from Blocked and "
                "choose the correct input device.\n"
                "4. If microphone access still fails, open `chrome://settings/content/microphone` "
                "and test/reset the default device.\n"
                "5. Allow microphone separately for `bey.chat` if you use the "
                "embedded avatar."
            )
            st.link_button(
                "Open avatar directly (recommended for microphone)",
                avatar_url,
                use_container_width=True,
            )
            st.caption(
                "For local development, use http://localhost:8501 rather than "
                "the computer's network/IP address."
            )
            st.html(
                """
                <div style="font-family:sans-serif">
                  <button id="mic-test" type="button">Request microphone access</button>
                  <div id="mic-status" style="margin-top:.5rem">Not tested</div>
                </div>
                <script>
                  const button = document.getElementById("mic-test");
                  const status = document.getElementById("mic-status");
                  button.addEventListener("click", async () => {
                    status.textContent = "Requesting...";
                    try {
                      const stream = await navigator.mediaDevices.getUserMedia({audio: true});
                      stream.getTracks().forEach(track => track.stop());
                      status.textContent = "Microphone access OK";
                    } catch (error) {
                      status.textContent = "Microphone blocked: " + error.name;
                    }
                  });
                </script>
                """,
                unsafe_allow_javascript=True,
            )

        st.iframe(avatar_url, width="stretch", height="stretch")

elif st.session_state.stage == "report":
    # REPORT SECTION: convert the interview transcript into a Groq scorecard.
    st.subheader("Interview scorecard")
    if st.session_state.get("interview_error"):
        st.warning(
            "The interview connection failed, so this report may be incomplete. "
            "The technical error is shown below."
        )
        with st.expander("Interview connection error"):
            st.code(st.session_state.interview_error)
    try:
        llm = make_llm()
        video_transcript_missing = (
            st.session_state.mode == "Video Interview"
            and not st.session_state.video_transcript.strip()
        )
        if st.session_state.mode == "Text Interview" or not st.session_state.video_transcript:
            transcript = "\n".join(
                f"{message['role'].title()}: {message['content']}"
                for message in st.session_state.messages
            )
        else:
            transcript = st.session_state.video_transcript

        if video_transcript_missing:
            st.warning(
                "No video transcript was available from the embedded public avatar. "
                "This scorecard is transcript-limited and should not be treated as "
                "a verified performance score."
            )
            transcript = (
                "The video interview ended, but no transcript was returned by the "
                "embedded public avatar. Evaluate conservatively from the candidate "
                "resume and target role, and clearly reduce confidence in interview "
                "communication or technical claims."
            )

        report = llm.evaluate_interview(
            transcript=transcript,
            role=st.session_state.target_role,
            resume_summary=st.session_state.resume_summary,
        )
        if not isinstance(report, dict):
            raise ValueError("The evaluator returned an unexpected response.")

        # Normalize AI JSON values that may arrive as strings or invalid types.
        def as_int(value, default=0):
            try:
                return int(value)
            except (TypeError, ValueError):
                return default

        # Normalize strengths/improvements to displayable text lists.
        def as_list(value):
            if isinstance(value, list):
                return [str(item) for item in value]
            if isinstance(value, str) and value.strip():
                return [value]
            return []

        # Score summary section.
        overall = max(0, min(100, as_int(report.get("overall_score", 0))))
        st.metric("Overall score", f"{overall} / 100")
        st.progress(overall)

        # Three category metrics section.
        c1, c2, c3 = st.columns(3)
        c1.metric("Technical / role fit", f"{max(0, min(10, as_int(report.get('technical_score', 0))))} / 10")
        c2.metric("Communication", f"{max(0, min(10, as_int(report.get('communication_score', 0))))} / 10")
        c3.metric("Resume alignment", f"{max(0, min(10, as_int(report.get('resume_alignment_score', 0))))} / 10")

        # Two-column strengths and improvements section.
        left, right = st.columns(2)
        with left:
            st.markdown("### Key strengths")
            for item in as_list(report.get("strengths", [])):
                st.markdown(f"- {item}")
        with right:
            st.markdown("### Areas for improvement")
            for item in as_list(report.get("improvements", [])):
                st.markdown(f"- {item}")

        # Expandable explanatory sections.
        with st.expander("Feedback summary"):
            st.write(report.get("feedback_summary", "No feedback summary was provided."))
        with st.expander("Sample better answer"):
            st.write(report.get("sample_better_answer", "No sample answer was provided."))

    except Exception as exc:
        st.error("Could not generate the scorecard.")
        with st.expander("Technical error details"):
            st.code(str(exc))

    # Restart control: clear session-specific interview data.
    if st.button("Start another interview"):
        if "avatar_session" in st.session_state:
            del st.session_state.avatar_session
        reset_interview()
        st.rerun()
