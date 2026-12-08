"""Token APIs — proof-of-identity strings, from simplest to signed.

API #9: GET /tokens/generate
Generates a token that contains NOTHING: a random UUID (version 4),
like `9f1c2b7e-4a5d-4e8f-b123-0a1b2c3d4e5f`. No user, no expiry, no
permissions, no signature — 122 bits of randomness in a standard
shape, and that is all.

This is called an *opaque* token: it means nothing by itself. A
server can only use such a token if it stored a copy when issuing it
("is this exact string in my list?") — and this API deliberately
stores nothing, so the tokens it hands out cannot be verified later.
They are, on purpose, useless.

That uselessness is the lesson, and it sets up everything after it:
- Session IDs (APIs #7/#8) are opaque too — but Panda stores them
  in cookie_sessions.txt, which is what makes them work.
- Token sessions (APIs #10-#12 below) store UUID tokens the same
  way, which is what makes *them* work.
- A JWT (coming later) is the opposite design: the token itself
  carries signed data, so any server can verify it without storage.

Same word "token", three very different machines. This API is the
bare metal: randomness, formatted.

APIs #10-#12: token sessions
The same session machine as APIs #7/#8, with two changes: the
session ID is a UUID token (from API #9's generation), and the
client carries the token itself instead of a cookie carrying it
automatically. Sessions live in token_sessions.txt, one line each:

    token,session_data,expiry_time

API #10: GET /token-sessions/create?data=<text>
Stores your data under a fresh UUID token and returns the token in
the response body. No cookie is set — keeping the token safe is
now the client's job.

API #11: GET /token-sessions/data-by-url?token=<token>
Reads your data back with the token sent in the URL. Easy to test
from a browser address bar — and a lesson in itself: URLs get
logged, bookmarked, and shared, so real systems avoid putting
tokens in them.

API #12: GET /token-sessions/data-by-header
Reads your data back with the token sent in the header
`Authorization: Bearer <token>` — the standard way APIs and mobile
apps present tokens, because they have no cookie jar.

Both read APIs share one lookup and answer the same way:
- active          -> 200, your data + seconds remaining
- no token        -> 401, status "no_token"
- unknown token   -> 401, status "unknown_token"
- expired token   -> 401, status "expired_token", line purged
401 Unauthorized is the conventional answer to every token failure;
the body's status field says which failure it was. (Cookie
sessions used 400/404/410 instead — same machine, different
conventions, worth comparing.)

One more contrast with cookie sessions: animal IDs had only 10,000
possibilities, so creation needed a collision-redraw loop. A UUID
has 2^122 possibilities, so token creation just generates one —
collisions are not a practical concern. That is why real session
IDs look like UUIDs.
"""
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request

tokens_bp = Blueprint("tokens", __name__)

# One lock for all token-session file access (single-process demo).
_lock = threading.Lock()


def _token_session_file() -> Path:
    return Path(current_app.config["TOKEN_SESSION_FILE"])


def _token_lifetime_seconds() -> int:
    return int(current_app.config["TOKEN_SESSION_LIFETIME_SECONDS"])


def _parse_line(line: str):
    """Parse `token,data,expiry` — data may contain commas, so split
    on the first comma (token) and the last comma (expiry)."""
    token, sep, rest = line.partition(",")
    data, sep2, expiry_raw = rest.rpartition(",")
    if not sep or not sep2 or not token:
        return None
    try:
        expiry = datetime.fromisoformat(expiry_raw)
    except ValueError:
        return None
    return token, data, expiry


def _read_token_sessions() -> dict:
    """Read the whole token session file: {token: (data, expiry)}."""
    path = _token_session_file()
    sessions = {}
    if not path.exists():
        return sessions
    for line in path.read_text(encoding="utf-8").splitlines():
        parsed = _parse_line(line.strip())
        if parsed is not None:
            token, data, expiry = parsed
            sessions[token] = (data, expiry)
    return sessions


def _append_token_session(token: str, data: str, expiry: datetime) -> None:
    """Append one token session record as a new line in the file."""
    path = _token_session_file()
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"{token},{data},{expiry.isoformat()}\n")


def _rewrite_token_sessions(sessions: dict) -> None:
    """Rewrite the file from the in-memory dict (used to purge a line)."""
    path = _token_session_file()
    lines = [f"{tok},{data},{expiry.isoformat()}" for tok, (data, expiry) in sessions.items()]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def check_token_session(token: str):
    """Check a token session for other APIs (used by /protected, API #16).

    Returns (status, data, expiry): status is "active", "unknown",
    or "expired". An expired token's line is purged from the file,
    same as in the data-by-url / data-by-header APIs.
    """
    now = datetime.now(timezone.utc)
    with _lock:
        sessions = _read_token_sessions()
        entry = sessions.get(token)
        if entry is not None and entry[1] <= now:
            del sessions[token]
            _rewrite_token_sessions(sessions)
            return "expired", entry[0], entry[1]
    if entry is None:
        return "unknown", None, None
    return "active", entry[0], entry[1]


@tokens_bp.route("/tokens/generate", methods=["GET"])
def generate_token():
    """Generate a random UUID token — opaque, carrying no information."""
    token = str(uuid.uuid4())
    return jsonify(
        service="panda",
        endpoint="/tokens/generate",
        message=(
            "Here is a token with nothing in it: a random UUID. It names no user, "
            "grants no permission, and expires never — and because Panda stored "
            "no copy, nobody can verify it later. Randomness, formatted."
        ),
        token=token,
        token_format="UUIDv4 (random)",
        contains="nothing — opaque token, no payload, no signature",
        generated_at=datetime.now(timezone.utc).isoformat(),
    )


@tokens_bp.route("/token-sessions/create", methods=["GET"])
def create_token_session():
    """Create a token session: store the data, return the token."""
    data = request.args.get("data")
    if data is None or data == "":
        return (
            jsonify(
                error="send your session data as ?data=<text> (e.g. /token-sessions/create?data=hello)",
                service="panda",
                endpoint="/token-sessions/create",
            ),
            400,
        )
    if "\n" in data or "\r" in data:
        return (
            jsonify(
                error="session data must be a single line (the session file stores one line per session)",
                service="panda",
                endpoint="/token-sessions/create",
            ),
            400,
        )

    lifetime = _token_lifetime_seconds()
    expiry = datetime.now(timezone.utc) + timedelta(seconds=lifetime)
    token = str(uuid.uuid4())
    with _lock:
        _append_token_session(token, data, expiry)

    return jsonify(
        service="panda",
        endpoint="/token-sessions/create",
        message=(
            "Token session created. Keep this token safe — no cookie carries it for you. "
            "Read your data back with /token-sessions/data-by-url?token=<token> or "
            "/token-sessions/data-by-header with an Authorization: Bearer header."
        ),
        token=token,
        session_data=data,
        expires_at=expiry.isoformat(),
        expires_in_seconds=lifetime,
    )


def _lookup_token_session(token: str, via: str, endpoint: str):
    """Shared lookup for both read APIs: find the token, enforce expiry.

    `via` is "url" or "header" — how the client presented the token.
    Returns a Flask response: 200 with the data, or 401 explaining
    which token failure happened.
    """
    now = datetime.now(timezone.utc)
    with _lock:
        sessions = _read_token_sessions()
        entry = sessions.get(token)
        expired = entry is not None and entry[1] <= now
        if expired:
            # Purge the dead line; the file only holds live sessions.
            del sessions[token]
            _rewrite_token_sessions(sessions)

    if entry is None:
        return (
            jsonify(
                error="unknown token — no such line in token_sessions.txt (was it created by /token-sessions/create?)",
                service="panda",
                endpoint=endpoint,
                status="unknown_token",
                token_received_via=via,
            ),
            401,
        )

    data, expiry = entry
    if expired:
        return (
            jsonify(
                error=f"this token expired at {expiry.isoformat()} — the session is gone; create a new one",
                service="panda",
                endpoint=endpoint,
                status="expired_token",
                token_received_via=via,
                expired_at=expiry.isoformat(),
            ),
            401,
        )

    return jsonify(
        service="panda",
        endpoint=endpoint,
        message="Token accepted — here is your session data.",
        status="active",
        token=token,
        token_received_via=via,
        session_data=data,
        expires_at=expiry.isoformat(),
        expires_in_seconds=int((expiry - now).total_seconds()),
    )


@tokens_bp.route("/token-sessions/data-by-url", methods=["GET"])
def token_session_data_by_url():
    """Read token-session data with the token sent in the URL."""
    token = request.args.get("token")
    if not token:
        return (
            jsonify(
                error="no token in the URL — send ?token=<your token> (create one with /token-sessions/create?data=<text>)",
                service="panda",
                endpoint="/token-sessions/data-by-url",
                status="no_token",
                token_received_via="url",
            ),
            401,
        )
    return _lookup_token_session(token, via="url", endpoint="/token-sessions/data-by-url")


@tokens_bp.route("/token-sessions/data-by-header", methods=["GET"])
def token_session_data_by_header():
    """Read token-session data with the token in the Authorization header."""
    header = request.headers.get("Authorization", "")
    parts = header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return (
            jsonify(
                error="send your token as a header: Authorization: Bearer <your token> (create one with /token-sessions/create?data=<text>)",
                service="panda",
                endpoint="/token-sessions/data-by-header",
                status="no_token",
                token_received_via="header",
            ),
            401,
        )
    return _lookup_token_session(parts[1], via="header", endpoint="/token-sessions/data-by-header")
