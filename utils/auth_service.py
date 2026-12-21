from contextlib import closing
import hashlib
import hmac
import secrets
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / ".data"
DB_PATH = DATA_DIR / "ai_interviewer.sqlite3"
DEMO_LIMIT = 5
ITERATIONS = 200_000


def _connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS demo_usage (
            usage_key TEXT PRIMARY KEY,
            used INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()
    return connection


def normalize_email(email: str) -> str:
    return email.strip().lower()


def _hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        ITERATIONS,
    ).hex()


def create_user(name: str, email: str, password: str) -> tuple[bool, str]:
    name = name.strip()
    email = normalize_email(email)
    if len(name) < 2:
        return False, "Enter your name."
    if "@" not in email or "." not in email:
        return False, "Enter a valid email."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    salt = secrets.token_hex(16)
    password_hash = _hash_password(password, salt)

    try:
        with closing(_connect()) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT INTO users (name, email, password_hash, salt)
                    VALUES (?, ?, ?, ?)
                    """,
                    (name, email, password_hash, salt),
                )
        return True, "Account created."
    except sqlite3.IntegrityError:
        return False, "An account already exists for this email."


def authenticate(email: str, password: str):
    email = normalize_email(email)
    with closing(_connect()) as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
    if not user:
        return None
    expected = _hash_password(password, user["salt"])
    if not hmac.compare_digest(expected, user["password_hash"]):
        return None
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
    }


def consume_demo(usage_key: str) -> tuple[bool, int]:
    usage_key = (usage_key or "session").strip() or "session"
    with closing(_connect()) as connection:
        with connection:
            row = connection.execute(
                "SELECT used FROM demo_usage WHERE usage_key = ?", (usage_key,)
            ).fetchone()
            used = int(row["used"]) if row else 0
            if used >= DEMO_LIMIT:
                return False, used
            used += 1
            connection.execute(
                """
                INSERT INTO demo_usage (usage_key, used, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(usage_key) DO UPDATE SET
                    used = excluded.used,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (usage_key, used),
            )
    return True, used


def demo_usage(usage_key: str) -> int:
    with closing(_connect()) as connection:
        row = connection.execute(
            "SELECT used FROM demo_usage WHERE usage_key = ?", (usage_key,)
        ).fetchone()
    return int(row["used"]) if row else 0


def google_auth_provider(secrets) -> str | None:
    """Return 'google', '' (default [auth]), or None when OIDC isn't configured."""
    try:
        auth = secrets.get("auth")
        if not auth:
            return None
        if not (auth.get("redirect_uri") and auth.get("cookie_secret")):
            return None
        google = auth.get("google")
        if google and google.get("client_id") and google.get("client_secret"):
            return "google"
        if auth.get("client_id") and auth.get("client_secret"):
            return ""
    except Exception:
        return None
    return None


def google_auth_issues(secrets) -> list[str]:
    """Return human-readable reasons why Google/Gmail login cannot start yet."""
    import importlib.util

    issues: list[str] = []
    if importlib.util.find_spec("authlib") is None:
        issues.append('Install the auth dependency: `pip install "streamlit[auth]"`')
    if google_auth_provider(secrets) is None:
        issues.append(
            "Create `.streamlit/secrets.toml` from `.streamlit/secrets.toml.example` "
            "with your Google OAuth `client_id`, `client_secret`, `cookie_secret`, "
            "and matching `redirect_uri` (e.g. `http://localhost:8502/oauth2callback`)"
        )
    return issues


def st_user_profile(user_obj) -> dict | None:
    """Convert Streamlit's st.user proxy into a plain user dict if signed in."""
    try:
        if getattr(user_obj, "is_logged_in", False):
            email = getattr(user_obj, "email", "") or ""
            name = (
                getattr(user_obj, "name", None)
                or (email.split("@")[0] if email else "Google User")
            )
            return {
                "id": f"google:{email or name}",
                "name": name,
                "email": email,
                "provider": "google",
            }
    except Exception:
        return None
    return None
