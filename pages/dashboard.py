import base64
from datetime import datetime
import html
import os
from pathlib import Path
import time
import uuid

from dotenv import load_dotenv
import streamlit as st

from utils.auth_service import DEMO_LIMIT, consume_demo
from utils.llm_service import GroqService
from utils.resume_parser import parse_resume, resume_too_short


# ── Constants & Helpers ──────────────────────────────────────────

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MIN_TYPING_SECONDS = 1.3


def load_svg_avatar(filename: str) -> str:
    avatar_path = PROJECT_ROOT / "assets" / filename
    encoded = base64.b64encode(avatar_path.read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


VARSHA_AVATAR = load_svg_avatar("varsha-avatar.svg")
USER_AVATAR = load_svg_avatar("user-avatar.svg")


# Page config MUST be the first Streamlit command in the script.
st.set_page_config(
    page_title="Dashboard | AI Interviewer",
    page_icon=":material/psychology:",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def now_label() -> str:
    return datetime.now().strftime("%I:%M %p").lstrip("0")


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


def get_secret(name: str):
    try:
        return st.secrets.get(name)
    except Exception:
        return None


def get_env_or_secret(name: str):
    return os.getenv(name) or get_secret(name)


def groq_configured() -> bool:
    return bool(get_env_or_secret("GROQ_API_KEY"))


def make_llm() -> GroqService:
    api_key = get_env_or_secret("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")
    return GroqService(api_key=api_key)


def configured_avatar_embed_url():
    """Use a provider-supplied URL, or the documented Bey agent iframe URL."""
    configured_url = get_env_or_secret("BEYOND_PRESENCE_EMBED_URL")
    if configured_url:
        return configured_url
    agent_id = (
        st.session_state.get("agent_id", "").strip()
        or get_env_or_secret("BEYOND_PRESENCE_AGENT_ID")
        or ""
    )
    return f"https://bey.chat/{agent_id}" if agent_id else None


def init_state() -> None:
    defaults = {
        "stage": "onboarding",
        "nav_open": False,
        "messages": [],
        "onboarding_messages": [],
        "onboarding_step": "greeting",
        "pending_bot_reply": None,
        "onboarding_greet_pending": True,
        "question_count": 0,
        "interview_complete": False,
        "resume_text": "",
        "resume_summary": "",
        "candidate_name": "",
        "target_role": "",
        "candidate_self_intro": "",
        "mode": "Text Interview",
        "max_questions": 5,
        "video_transcript": "",
        "interview_error": "",
        "avatar_id": "",
        "agent_id": "",
        "report": None,
        "report_error": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_interview() -> None:
    st.session_state.stage = "onboarding"
    st.session_state.nav_open = False
    st.session_state.messages = []
    st.session_state.onboarding_messages = []
    st.session_state.onboarding_step = "greeting"
    st.session_state.pending_bot_reply = None
    st.session_state.onboarding_greet_pending = True
    st.session_state.candidate_name = ""
    st.session_state.target_role = ""
    st.session_state.candidate_self_intro = ""
    st.session_state.mode = "Text Interview"
    st.session_state.max_questions = 5
    st.session_state.question_count = 0
    st.session_state.interview_complete = False
    st.session_state.resume_text = ""
    st.session_state.resume_summary = ""
    st.session_state.video_transcript = ""
    st.session_state.interview_error = ""
    st.session_state.report = None
    st.session_state.report_error = ""


def logout_user() -> None:
    for key in ("auth_user", "demo_authorized", "demo_last_entry", "demo_uses"):
        st.session_state.pop(key, None)
    reset_interview()


def append_message(target_key: str, role: str, content: str) -> None:
    st.session_state[target_key].append(
        {
            "id": uuid.uuid4().hex[:10],
            "role": role,
            "content": content,
            "time": now_label(),
        }
    )


def typing_bubble_html() -> str:
    return (
        "<div class='varsha-typing-row'>"
        f"  <img class='varsha-typing-avatar' src='{VARSHA_AVATAR}' alt='Varsha typing' />"
        "  <div class='varsha-typing-bubble'>"
        "    <span>Varsha is typing...</span>"
        "    <span class='typing-dots'><i></i><i></i><i></i></span>"
        "  </div>"
        "</div>"
    )


def render_chat_bubble(msg: dict, msg_key: str) -> None:
    import re
    role = msg["role"]
    timestamp = html.escape(str(msg.get("time") or now_label()))
    content_html = html.escape(str(msg["content"]))
    content_html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", content_html)
    if role == "assistant":
        with st.container(key=f"msg_bot_{msg_key}"):
            with st.chat_message("assistant", avatar=VARSHA_AVATAR):
                st.markdown(
                    "<div class='chat-sender'>Varsha</div>"
                    f"<div class='chat-text'>{content_html}</div>"
                    f"<div class='chat-meta-bot'>{timestamp}</div>",
                    unsafe_allow_html=True,
                )
    else:
        with st.container(key=f"msg_user_{msg_key}"):
            with st.chat_message("user", avatar=USER_AVATAR):
                st.markdown(
                    f"<div class='chat-text'>{content_html}</div>"
                    f"<div class='chat-meta-user'>{timestamp}"
                    "<span class='chat-ticks'>✓✓</span></div>",
                    unsafe_allow_html=True,
                )


def chat_header_html(
    *,
    is_online: bool,
    status_note: str,
    question_badge: str = "",
    is_typing: bool = False,
) -> str:
    state_cls = "online" if is_online else "offline"
    state_text = "Online" if is_online else "Offline"
    safe_note = html.escape(status_note)
    note_cls = "chat-status-note typing" if is_typing else "chat-status-note"
    q_html = (
        f"<span class='chat-q-badge'>{html.escape(question_badge)}</span>"
        if question_badge
        else ""
    )
    return (
        "<div class='chat-card-header'>"
        "  <div class='chat-header-left'>"
        "    <div class='chat-bot-avatar-wrap'>"
        f"      <img class='chat-bot-avatar' src='{VARSHA_AVATAR}' alt='Varsha AI avatar' />"
        f"      <span class='status-dot {state_cls}' title='{state_text}'></span>"
        "    </div>"
        "    <div class='chat-bot-info'>"
        "      <div class='chat-bot-name-row'>"
        "        <span class='chat-bot-name'>Varsha</span>"
        "        <span class='chat-bot-tag'>AI</span>"
        "      </div>"
        "      <div class='chat-status-line'>"
        f"        <span class='chat-status-pill {state_cls}'>● {state_text}</span>"
        f"        <span class='{note_cls}'>{safe_note}</span>"
        "      </div>"
        "    </div>"
        "  </div>"
        f"  <div class='chat-header-right'>{q_html}</div>"
        "</div>"
    )


def inject_scroll_and_swipe_js() -> None:
    """Keep chat scrolled to bottom as new messages arrive + swipe to toggle nav."""
    st.html(
        """
        <script>
        (function () {
          function scrollToBottom(force) {
            const box = document.querySelector(".st-key-chat_scroll");
            if (!box) return;
            const distance = box.scrollHeight - box.scrollTop - box.clientHeight;
            if (force || distance < 160) {
              box.scrollTop = box.scrollHeight;
            }
          }

          // Track message count so brand-new messages always scroll older ones up!
          function bindObserver() {
            const box = document.querySelector(".st-key-chat_scroll");
            if (!box || box.__aiObserverBound) return;
            box.__aiObserverBound = true;
            box.__lastCount = box.querySelectorAll('[data-testid="stChatMessage"], .varsha-typing-row').length;

            const hasResume = !!box.querySelector('.st-key-msg_bot_resume');
            scrollToBottom(true);
            requestAnimationFrame(() => scrollToBottom(true));
            setTimeout(() => scrollToBottom(hasResume || true), 180);

            const obs = new MutationObserver(() => {
              const count = box.querySelectorAll('[data-testid="stChatMessage"], .varsha-typing-row').length;
              const grew = count > box.__lastCount;
              box.__lastCount = count;
              if (grew) scrollToBottom(true);
            });
            obs.observe(box, { childList: true, subtree: true });
          }

          function focusComposer() {
            const ta = document.querySelector('.st-key-chat_footer [data-testid="stChatInput"] textarea');
            if (!ta || ta.disabled) return;
            const active = document.activeElement;
            if (active && (active.tagName === "INPUT" || active.tagName === "TEXTAREA")) return;
            try {
              ta.focus({ preventScroll: true });
            } catch (e) {
              ta.focus();
            }
          }

          bindObserver();
          focusComposer();
          // Retry briefly in case Streamlit hydrates container right after script runs
          let tries = 0;
          const timer = setInterval(() => {
            bindObserver();
            focusComposer();
            if (++tries > 12) clearInterval(timer);
          }, 150);

          // Touch-swipe from left edge opens drawer; swipe left on drawer closes it
          if (!window.__aiNavSwipeBound) {
            window.__aiNavSwipeBound = true;
            let startX = null;
            let startY = null;
            let inDrawer = false;

            document.addEventListener("touchstart", (e) => {
              if (e.touches.length !== 1) return;
              startX = e.touches[0].clientX;
              startY = e.touches[0].clientY;
              inDrawer = !!e.target.closest(".st-key-nav_drawer");
            }, { passive: true });

            document.addEventListener("touchend", (e) => {
              if (startX === null || startY === null || e.changedTouches.length !== 1) return;
              const dx = e.changedTouches[0].clientX - startX;
              const dy = Math.abs(e.changedTouches[0].clientY - startY);
              const fromEdge = startX <= 36;
              startX = null;
              startY = null;
              if (dy > 60) return;

              const drawerOpen = !!document.querySelector(".st-key-nav_drawer");
              if (!drawerOpen && fromEdge && dx > 60) {
                const openBtn = document.querySelector(".st-key-nav_toggle_btn button");
                if (openBtn) openBtn.click();
              } else if (drawerOpen && inDrawer && dx < -60) {
                const closeBtn = document.querySelector(".st-key-nav_close_btn button");
                if (closeBtn) closeBtn.click();
              }
            }, { passive: true });
          }
        })();
        </script>
        """,
        unsafe_allow_javascript=True,
    )


def show_onboarding_typing_reply(
    header_slot,
    typing_slot,
    reply_text: str,
    *,
    is_online: bool,
    idle_note: str,
    delay: float = MIN_TYPING_SECONDS,
) -> None:
    """Display 'Varsha is typing...' briefly, then reveal reply smoothly."""
    header_slot.markdown(
        chat_header_html(
            is_online=is_online,
            status_note="Varsha is typing...",
            is_typing=True,
        ),
        unsafe_allow_html=True,
    )
    typing_slot.markdown(typing_bubble_html(), unsafe_allow_html=True)
    time.sleep(delay)

    msg = {
        "id": uuid.uuid4().hex[:10],
        "role": "assistant",
        "content": reply_text,
        "time": now_label(),
    }
    st.session_state.onboarding_messages.append(msg)
    typing_slot.empty()
    with typing_slot.container():
        render_chat_bubble(msg, f"onb_typed_{msg['id']}")

    header_slot.markdown(
        chat_header_html(
            is_online=is_online,
            status_note=idle_note,
            is_typing=False,
        ),
        unsafe_allow_html=True,
    )


def run_interview_turn(header_slot, typing_slot) -> None:
    """Show typing indicator while Groq responds with a natural minimum duration."""
    q_badge = f"Q {st.session_state.question_count}/{st.session_state.max_questions}"
    header_slot.markdown(
        chat_header_html(
            is_online=True,
            status_note="Varsha is typing...",
            question_badge=q_badge,
            is_typing=True,
        ),
        unsafe_allow_html=True,
    )
    typing_slot.markdown(typing_bubble_html(), unsafe_allow_html=True)

    started = time.monotonic()
    try:
        llm = make_llm()
        api_messages = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages
        ]
        response = llm.text_interview_turn(
            messages=api_messages,
            name=st.session_state.candidate_name,
            role=st.session_state.target_role,
            resume_summary=st.session_state.resume_summary,
            max_questions=st.session_state.max_questions,
            question_count=st.session_state.question_count,
            candidate_self_intro=st.session_state.candidate_self_intro,
        )
        elapsed = time.monotonic() - started
        if elapsed < MIN_TYPING_SECONDS:
            time.sleep(MIN_TYPING_SECONDS - elapsed)

        append_message("messages", "assistant", response["message"])
        st.session_state.question_count = response["question_count"]
        st.session_state.interview_complete = response["complete"]
        st.session_state.interview_error = ""
        typing_slot.empty()
        st.rerun()
    except Exception as exc:
        elapsed = time.monotonic() - started
        if elapsed < 0.8:
            time.sleep(0.8 - elapsed)
        typing_slot.empty()
        st.session_state.interview_error = str(exc)
        st.rerun()


# ── Auth & Demo Access Gate ──────────────────────────────────────

demo_requested = st.query_params.get("demo") == "1"
auth_user = st.session_state.get("auth_user")
authenticated = bool(auth_user)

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


init_state()

dashboard_css = (PROJECT_ROOT / "dashboard_theme.css").read_text(encoding="utf-8")
st.html(f"<style>{dashboard_css}</style>")


# ── Bot Online / Offline Status ──────────────────────────────────

api_ready = groq_configured()
has_connection_error = bool(st.session_state.interview_error)
bot_online = api_ready and not has_connection_error

if not api_ready:
    default_status_note = "API key missing"
elif has_connection_error:
    default_status_note = "Connection lost"
elif st.session_state.stage == "onboarding":
    default_status_note = "Ready to start"
elif st.session_state.interview_complete:
    default_status_note = "Interview done"
elif st.session_state.mode == "Video Interview":
    default_status_note = "Video mode"
else:
    default_status_note = st.session_state.target_role or "Listening..."


# ── Slim Top Bar (Toggle Icon + Brand + Mini Status) ─────────────

with st.container(border=False, key="top_nav_bar"):
    t_btn, t_brand = st.columns([0.14, 0.86], vertical_alignment="center")
    with t_btn:
        toggle_icon = ":material/close:" if st.session_state.nav_open else ":material/menu:"
        if st.button(
            "",
            icon=toggle_icon,
            help="Toggle navigation menu",
            key="nav_toggle_btn",
        ):
            st.session_state.nav_open = not st.session_state.nav_open
            st.rerun()
    with t_brand:
        mini_cls = "online" if bot_online else "offline"
        mini_label = "Online" if bot_online else "Offline"
        st.markdown(
            f"""
            <div class="topbar-brand-wrap">
              <div class="topbar-brand">
                <span class="topbar-brand-mark">AI</span>
                <span>AI Interviewer</span>
              </div>
              <span class="topbar-mini-status {mini_cls}">● {mini_label}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ── Collapsible Overlay Drawer (LEFT on desktop, TOP on mobile) ──

can_view_report = (
    st.session_state.stage == "report"
    or st.session_state.interview_complete
    or len(st.session_state.messages) >= 1
    or bool(st.session_state.interview_error)
)

if st.session_state.nav_open:
    st.markdown("<div class='nav-backdrop'></div>", unsafe_allow_html=True)
    with st.container(border=False, key="nav_drawer"):
        d_left, d_right = st.columns([0.82, 0.18], vertical_alignment="center")
        with d_left:
            st.markdown(
                """
                <div class="nav-brand">
                  <div class="nav-brand-mark">AI</div>
                  <div>
                    <div class="nav-brand-title">AI Interviewer</div>
                    <div class="nav-brand-sub">Resume-aware coach</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with d_right:
            if st.button("", icon=":material/close:", help="Close menu", key="nav_close_btn"):
                st.session_state.nav_open = False
                st.rerun()

        st.markdown("<div class='nav-divider'></div>", unsafe_allow_html=True)

        if authenticated and isinstance(auth_user, dict):
            display_name = html.escape(auth_user.get("name", "Candidate"))
            display_email = html.escape(auth_user.get("email", ""))
            st.markdown(
                f"""
                <div class="nav-account-card">
                  <div class="nav-account-row">
                    <img class="nav-avatar-img" src="{USER_AVATAR}" alt="User profile avatar" />
                    <div style="min-width:0">
                      <div class="nav-account-name">{display_name}</div>
                      <div class="nav-account-meta">{display_email}</div>
                    </div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            used_count = int(st.session_state.get("demo_uses", 1))
            pct = min(100, int((used_count / DEMO_LIMIT) * 100))
            st.markdown(
                f"""
                <div class="nav-account-card">
                  <div class="nav-account-row">
                    <img class="nav-avatar-img" src="{USER_AVATAR}" alt="Demo user avatar" />
                    <div>
                      <div class="nav-account-name">Demo session</div>
                      <div class="nav-account-meta">{used_count} of {DEMO_LIMIT} uses used</div>
                    </div>
                  </div>
                  <div class="nav-demo-track">
                    <div class="nav-demo-fill" style="width:{pct}%"></div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("<div class='nav-section-label'>Navigation</div>", unsafe_allow_html=True)

        interview_active = st.session_state.stage in ("onboarding", "interview")
        if st.button(
            "Interview chat",
            icon=":material/chat:",
            type="primary" if interview_active else "secondary",
            width="stretch",
            key="nav_interview",
        ):
            st.session_state.nav_open = False
            if st.session_state.stage == "report":
                st.session_state.stage = (
                    "interview"
                    if st.session_state.resume_summary or st.session_state.messages
                    else "onboarding"
                )
            st.rerun()

        if st.button(
            "Scorecard",
            icon=":material/analytics:",
            type="primary" if st.session_state.stage == "report" else "secondary",
            disabled=not can_view_report,
            width="stretch",
            key="nav_scorecard",
        ):
            st.session_state.nav_open = False
            st.session_state.stage = "report"
            st.rerun()

        if st.button(
            "Home website",
            icon=":material/home:",
            type="secondary",
            width="stretch",
            key="nav_home",
        ):
            st.session_state.nav_open = False
            st.switch_page("app.py")

        if st.session_state.candidate_name or st.session_state.target_role:
            st.markdown("<div class='nav-section-label'>Current session</div>", unsafe_allow_html=True)
            name_val = html.escape(st.session_state.candidate_name or "—")
            role_val = html.escape(st.session_state.target_role or "—")
            mode_val = html.escape(st.session_state.mode)
            q_val = f"{st.session_state.question_count} / {st.session_state.max_questions}"
            st.markdown(
                f"""
                <div class="nav-session-card">
                  <div class="nav-kv"><span>Candidate</span><strong>{name_val}</strong></div>
                  <div class="nav-kv"><span>Role</span><strong>{role_val}</strong></div>
                  <div class="nav-kv"><span>Mode</span><strong>{mode_val}</strong></div>
                  <div class="nav-kv"><span>Questions</span><strong>{q_val}</strong></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("<div class='nav-section-label'>Actions</div>", unsafe_allow_html=True)

        if (
            st.session_state.stage == "interview"
            and not st.session_state.interview_complete
        ):
            if st.button(
                "End & view score",
                icon=":material/stop_circle:",
                type="secondary",
                width="stretch",
                key="nav_end_interview",
            ):
                st.session_state.nav_open = False
                st.session_state.interview_complete = True
                st.session_state.stage = "report"
                st.rerun()

        if st.button(
            "New interview",
            icon=":material/refresh:",
            type="secondary",
            width="stretch",
            key="nav_reset",
        ):
            reset_interview()
            st.rerun()

        if authenticated:
            if st.button(
                "Log out",
                icon=":material/logout:",
                type="secondary",
                width="stretch",
                key="nav_logout",
            ):
                logout_user()
                st.switch_page("pages/login.py")
        else:
            c_login, c_signup = st.columns(2)
            with c_login:
                if st.button("Login", width="stretch", key="nav_login"):
                    st.session_state.nav_open = False
                    st.switch_page("pages/login.py")
            with c_signup:
                if st.button("Sign up", type="primary", width="stretch", key="nav_signup"):
                    st.session_state.nav_open = False
                    st.switch_page("pages/signup.py")


# ── Stage: Onboarding (Mobile-Vertical WhatsApp Chat Card) ───────

if st.session_state.stage == "onboarding":
    with st.container(border=False, key="chat_card"):
        header_slot = st.empty()
        header_slot.markdown(
            chat_header_html(
                is_online=bot_online,
                status_note=default_status_note,
            ),
            unsafe_allow_html=True,
        )

        # height=480 enables Streamlit's native scroll container; CSS flex fills viewport
        with st.container(height=480, border=False, key="chat_scroll"):
            if st.session_state.onboarding_step == "resume":
                st.markdown(
                    "<div class='chat-date-divider'><span>Interview Setup</span></div>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    "<div class='chat-date-divider'><span>Today · Interview Setup</span></div>",
                    unsafe_allow_html=True,
                )

            if not api_ready:
                st.warning(
                    "Add `GROQ_API_KEY` to `.env` or Streamlit secrets to bring Varsha online.",
                    icon=":material/warning:",
                )

            if st.session_state.onboarding_step != "resume":
                for idx, message in enumerate(st.session_state.onboarding_messages):
                    render_chat_bubble(message, f"onb_{idx}_{message.get('id', idx)}")

            typing_slot = st.empty()

            if (
                not st.session_state.onboarding_messages
                and st.session_state.onboarding_greet_pending
            ):
                st.session_state.onboarding_greet_pending = False
                show_onboarding_typing_reply(
                    header_slot,
                    typing_slot,
                    "Hello! I'm **Varsha**, your AI interviewer. Ready to practice for your next role? Say hi to get started!",
                    is_online=bot_online,
                    idle_note=default_status_note,
                    delay=1.2,
                )

            if st.session_state.pending_bot_reply and st.session_state.onboarding_step != "resume":
                reply_text = st.session_state.pending_bot_reply
                st.session_state.pending_bot_reply = None
                show_onboarding_typing_reply(
                    header_slot,
                    typing_slot,
                    reply_text,
                    is_online=bot_online,
                    idle_note=default_status_note,
                    delay=MIN_TYPING_SECONDS,
                )
            elif st.session_state.pending_bot_reply and st.session_state.onboarding_step == "resume":
                st.session_state.pending_bot_reply = None

            if st.session_state.onboarding_step == "resume":
                with st.container(key="msg_bot_resume"):
                    with st.chat_message("assistant", avatar=VARSHA_AVATAR):
                        st.markdown(
                            "<div class='chat-sender'>Varsha</div>",
                            unsafe_allow_html=True,
                        )
                        resume = st.file_uploader(
                            "PDF or DOCX resume (max 20 MB)",
                            type=["pdf", "docx"],
                            key="chat_resume",
                        )
                        mode = st.segmented_control(
                            "Interview mode",
                            ["Text Interview", "Video Interview"],
                            default=st.session_state.mode,
                            key="chat_mode",
                        )
                        selected_mode = mode or "Text Interview"
                        max_questions = st.slider(
                            "Number of questions",
                            min_value=3,
                            max_value=20,
                            value=min(20, max(3, int(st.session_state.max_questions))),
                            key="chat_questions",
                        )
                        if st.button(
                            "Start interview",
                            icon=":material/play_arrow:",
                            type="primary",
                            width="stretch",
                            key="start_interview_btn",
                        ):
                            if resume is None:
                                st.error("Please upload your resume first.")
                            elif resume.size > 20 * 1024 * 1024:
                                st.error("Resume exceeds the 20 MB size limit.")
                            elif not api_ready:
                                st.error("GROQ_API_KEY is not configured.")
                            else:
                                try:
                                    with st.spinner("Analyzing resume..."):
                                        resume_text = parse_resume(resume.getvalue(), resume.name)
                                        if resume_too_short(resume_text):
                                            st.error(
                                                "No usable text found. Upload a text-based PDF or DOCX."
                                            )
                                            st.stop()

                                        llm = make_llm()
                                        profile = llm.analyze_resume(
                                            resume_text, st.session_state.target_role
                                        )
                                        summary = profile.get("summary") or resume_text[:5000]

                                        st.session_state.resume_text = resume_text
                                        st.session_state.resume_summary = summary
                                        st.session_state.mode = selected_mode
                                        st.session_state.max_questions = max_questions
                                        st.session_state.messages = []
                                        st.session_state.question_count = 0
                                        st.session_state.interview_complete = False
                                        st.session_state.interview_error = ""
                                        st.session_state.report = None
                                        st.session_state.report_error = ""

                                        if selected_mode == "Text Interview":
                                            greeting = llm.start_text_interview(
                                                name=st.session_state.candidate_name,
                                                role=st.session_state.target_role,
                                                resume_summary=summary,
                                                max_questions=max_questions,
                                                candidate_self_intro=st.session_state.candidate_self_intro,
                                            )
                                            append_message("messages", "assistant", greeting)
                                            st.session_state.question_count = (
                                                min(1, max_questions) if "?" in greeting else 0
                                            )
                                    st.session_state.stage = "interview"
                                    st.rerun()
                                except Exception as exc:
                                    st.session_state.interview_error = str(exc)
                                    st.error(f"Could not prepare the interview: {exc}")

        with st.container(border=False, key="chat_footer"):
            if st.session_state.onboarding_step in (
                "greeting",
                "name",
                "role",
                "self_intro",
            ):
                placeholder_map = {
                    "greeting": "Say hi to begin...",
                    "name": "Your name...",
                    "role": "Target job role...",
                    "self_intro": "Tell me about yourself...",
                }
                answer = st.chat_input(
                    placeholder_map[st.session_state.onboarding_step],
                    key=f"onboarding_{st.session_state.onboarding_step}",
                )
                if answer:
                    text = answer.strip()
                    append_message("onboarding_messages", "user", text)
                    if st.session_state.onboarding_step == "greeting":
                        st.session_state.onboarding_step = "name"
                        st.session_state.pending_bot_reply = (
                            "Nice to meet you! What should I call you?"
                        )
                    elif st.session_state.onboarding_step == "name":
                        st.session_state.candidate_name = text
                        st.session_state.onboarding_step = "role"
                        st.session_state.pending_bot_reply = (
                            f"Great, **{text}**! What job role are you preparing for?"
                        )
                    elif st.session_state.onboarding_step == "role":
                        st.session_state.target_role = text
                        st.session_state.onboarding_step = "self_intro"
                        st.session_state.pending_bot_reply = (
                            f"Awesome — **{text}**. Tell me briefly about yourself."
                        )
                    else:
                        st.session_state.candidate_self_intro = text
                        st.session_state.onboarding_step = "resume"
                        st.session_state.pending_bot_reply = (
                            "Thanks! Upload your PDF or DOCX resume below and tap **Start interview**."
                        )
                    st.rerun()
            else:
                st.caption("Upload your resume above and tap Start interview.")


# ── Stage: Live Interview (Text or Video) ────────────────────────

elif st.session_state.stage == "interview":
    role_title = st.session_state.target_role or "Mock interview"

    if st.session_state.mode == "Text Interview":
        q_badge = f"Q {st.session_state.question_count}/{st.session_state.max_questions}"
        with st.container(border=False, key="chat_card"):
            header_slot = st.empty()
            header_slot.markdown(
                chat_header_html(
                    is_online=bot_online,
                    status_note=default_status_note,
                    question_badge=q_badge,
                ),
                unsafe_allow_html=True,
            )

            with st.container(height=480, border=False, key="chat_scroll"):
                st.markdown(
                    f"<div class='chat-date-divider'><span>Today · {html.escape(role_title)}</span></div>",
                    unsafe_allow_html=True,
                )

                for idx, message in enumerate(st.session_state.messages):
                    render_chat_bubble(message, f"int_{idx}_{message.get('id', idx)}")

                live_user_slot = st.empty()
                typing_slot = st.empty()

            with st.container(border=False, key="chat_footer"):
                if st.session_state.interview_error:
                    st.error(
                        "Connection to Groq failed. Check your key or try again.",
                        icon=":material/cloud_off:",
                    )
                    with st.expander("Technical error details"):
                        st.code(st.session_state.interview_error)
                    err_cols = st.columns(2)
                    with err_cols[0]:
                        if st.button(
                            "Retry",
                            icon=":material/refresh:",
                            type="primary",
                            width="stretch",
                            key="retry_turn_btn",
                        ):
                            st.session_state.interview_error = ""
                            run_interview_turn(header_slot, typing_slot)
                    with err_cols[1]:
                        if st.button(
                            "Scorecard",
                            icon=":material/analytics:",
                            type="secondary",
                            width="stretch",
                            key="err_scorecard_btn",
                        ):
                            st.session_state.stage = "report"
                            st.rerun()
                elif st.session_state.interview_complete:
                    st.success(
                        "Interview completed!",
                        icon=":material/check_circle:",
                    )
                    if st.button(
                        "View scorecard",
                        icon=":material/analytics:",
                        type="primary",
                        width="stretch",
                        key="view_scorecard_btn",
                    ):
                        st.session_state.stage = "report"
                        st.rerun()
                else:
                    answer = st.chat_input(
                        "Type your answer...",
                        submit_mode="disable",
                        key="interview_answer_input",
                    )
                    if answer:
                        append_message("messages", "user", answer.strip())
                        with live_user_slot.container():
                            render_chat_bubble(
                                st.session_state.messages[-1],
                                f"live_{len(st.session_state.messages)}",
                            )
                        run_interview_turn(header_slot, typing_slot)

    else:
        with st.container(border=False, key="content_wrap"):
            st.markdown(
                f"""
                <div class="dash-heading">
                  <div class="dash-eyebrow">Live video interview</div>
                  <h1 class="dash-title">{html.escape(role_title)}</h1>
                  <p class="dash-subtitle">Speak with your AI avatar below, then end to see your scorecard.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            avatar_url = configured_avatar_embed_url()
            video_online = bool(avatar_url) and not has_connection_error

            with st.container(border=False, key="video_card"):
                st.markdown(
                    chat_header_html(
                        is_online=video_online,
                        status_note="Video avatar ready" if video_online else "Embed URL missing",
                    ),
                    unsafe_allow_html=True,
                )

                with st.container(border=False, key="video_card_body"):
                    if not avatar_url:
                        st.error(
                            "Beyond Presence embed URL is not configured. "
                            "Set `BEYOND_PRESENCE_EMBED_URL` or `BEYOND_PRESENCE_AGENT_ID` in `.env`.",
                            icon=":material/videocam_off:",
                        )
                    else:
                        st.iframe(
                            avatar_url,
                            width="stretch",
                            height=480,
                            alt="Beyond Presence AI video interviewer session",
                        )

            st.space("small")
            vid_c1, vid_c2 = st.columns([2, 1])
            with vid_c1:
                if avatar_url:
                    st.link_button(
                        "Open avatar in new tab (for mic)",
                        avatar_url,
                        icon=":material/open_in_new:",
                        width="stretch",
                    )
            with vid_c2:
                if st.button(
                    "End & score",
                    icon=":material/analytics:",
                    type="primary",
                    width="stretch",
                    key="end_video_btn",
                ):
                    st.session_state.interview_complete = True
                    st.session_state.stage = "report"
                    st.rerun()

            with st.expander("Optional: paste video transcript", icon=":material/description:"):
                st.session_state.video_transcript = st.text_area(
                    "Video transcript",
                    value=st.session_state.video_transcript,
                    height=130,
                    placeholder="Paste transcript here before viewing scorecard...",
                    label_visibility="collapsed",
                )

            with st.expander("Microphone troubleshooting", icon=":material/mic:"):
                st.audio_input(
                    "Grant or test microphone access",
                    key="avatar_microphone_permission",
                    help="Confirm browser microphone permission for this app.",
                )
                st.markdown(
                    "1. Open site settings beside the address bar.\n"
                    "2. Allow **Microphone** and **Camera**, then reload.\n"
                    "3. Allow mic for `bey.chat` if using the embedded avatar."
                )


# ── Stage: Scorecard Report ──────────────────────────────────────

elif st.session_state.stage == "report":
    with st.container(border=False, key="content_wrap"):
        role_title = st.session_state.target_role or "Interview"
        st.markdown(
            f"""
            <div class="dash-heading">
              <div class="dash-eyebrow">Performance report</div>
              <h1 class="dash-title">Interview scorecard</h1>
              <p class="dash-subtitle">Actionable feedback for <strong>{html.escape(role_title)}</strong>.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.interview_error:
            st.warning(
                "The interview connection encountered an error, so this report may be incomplete.",
                icon=":material/warning:",
            )
            with st.expander("Interview connection error"):
                st.code(st.session_state.interview_error)

        video_transcript_missing = (
            st.session_state.mode == "Video Interview"
            and not st.session_state.video_transcript.strip()
        )

        if st.session_state.report is None and not st.session_state.report_error:
            try:
                with st.spinner("Generating your scorecard with Groq..."):
                    llm = make_llm()
                    if (
                        st.session_state.mode == "Text Interview"
                        or not st.session_state.video_transcript.strip()
                    ):
                        transcript = "\n".join(
                            f"{m['role'].title()}: {m['content']}"
                            for m in st.session_state.messages
                        )
                    else:
                        transcript = st.session_state.video_transcript

                    if video_transcript_missing:
                        transcript = (
                            "The video interview ended, but no transcript was returned by the "
                            "embedded public avatar. Evaluate conservatively from the candidate "
                            "resume and target role, and clearly reduce confidence in interview "
                            "communication or technical claims."
                        )
                    elif not transcript.strip():
                        transcript = "No interview messages were recorded."

                    report_data = llm.evaluate_interview(
                        transcript=transcript,
                        role=st.session_state.target_role or "Target Role",
                        resume_summary=st.session_state.resume_summary or "No resume summary provided.",
                    )
                    if not isinstance(report_data, dict):
                        raise ValueError("The evaluator returned an unexpected response.")
                    st.session_state.report = report_data
            except Exception as exc:
                st.session_state.report_error = str(exc)

        if video_transcript_missing:
            st.info(
                "No video transcript was pasted, so this scorecard is limited.",
                icon=":material/info:",
            )

        if st.session_state.report_error:
            st.error("Could not generate the scorecard.", icon=":material/error:")
            with st.expander("Technical error details"):
                st.code(st.session_state.report_error)
            if st.button("Retry evaluation", icon=":material/refresh:", type="primary"):
                st.session_state.report_error = ""
                st.rerun()
        elif st.session_state.report:
            report = st.session_state.report

            def as_int(value, default=0) -> int:
                try:
                    return int(value)
                except (TypeError, ValueError):
                    return default

            def as_list(value) -> list[str]:
                if isinstance(value, list):
                    return [str(item) for item in value]
                if isinstance(value, str) and value.strip():
                    return [value]
                return []

            overall = max(0, min(100, as_int(report.get("overall_score", 0))))
            tech = max(0, min(10, as_int(report.get("technical_score", 0))))
            comm = max(0, min(10, as_int(report.get("communication_score", 0))))
            align = max(0, min(10, as_int(report.get("resume_alignment_score", 0))))

            with st.container(border=False, key="score_hero_card"):
                st.metric("Overall score", f"{overall} / 100")
                st.progress(overall)

            st.space("small")
            c1, c2, c3 = st.columns(3)
            c1.metric("Technical / role fit", f"{tech} / 10")
            c2.metric("Communication", f"{comm} / 10")
            c3.metric("Resume alignment", f"{align} / 10")

            st.space("small")
            left, right = st.columns(2)
            with left:
                with st.container(border=True):
                    st.markdown("### Key strengths")
                    strengths = as_list(report.get("strengths", []))
                    if strengths:
                        for item in strengths:
                            st.markdown(f"- {item}")
                    else:
                        st.caption("No strengths listed.")
            with right:
                with st.container(border=True):
                    st.markdown("### Areas for improvement")
                    improvements = as_list(report.get("improvements", []))
                    if improvements:
                        for item in improvements:
                            st.markdown(f"- {item}")
                    else:
                        st.caption("No improvements listed.")

            with st.expander("Feedback summary", icon=":material/summarize:", expanded=True):
                st.write(report.get("feedback_summary", "No feedback summary was provided."))
            with st.expander("Sample better answer", icon=":material/auto_awesome:"):
                st.write(report.get("sample_better_answer", "No sample answer was provided."))

        st.space("small")
        r_c1, r_c2 = st.columns(2)
        with r_c1:
            if st.button(
                "Back to chat",
                icon=":material/chat:",
                type="secondary",
                width="stretch",
                key="report_back_btn",
            ):
                st.session_state.stage = (
                    "interview" if st.session_state.messages else "onboarding"
                )
                st.rerun()
        with r_c2:
            if st.button(
                "Start another interview",
                icon=":material/refresh:",
                type="primary",
                width="stretch",
                key="report_restart_btn",
            ):
                reset_interview()
                st.rerun()


# Run scroll + swipe JS AFTER the chat card DOM exists!
inject_scroll_and_swipe_js()
