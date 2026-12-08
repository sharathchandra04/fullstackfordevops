"""Session APIs — server-side sessions, built from scratch.

The cookie APIs before this one stored everything in the cookie
itself. Sessions flip that around: the data lives on the SERVER, and
the cookie carries only an ID. That one change is why real login
systems use sessions — the browser can hold the ID, but it cannot
read or tamper with the data behind it, and the server can revoke a
session at any moment.

API #7: GET /sessions/create?data=<text>
Creates a session. You send some data; the server generates a random
session ID — an animal name plus a number 1-100, like `cat42`, drawn
from a pool of 100 animals (100 x 100 = 10,000 possible IDs) — and
appends one line to the session file:

    session_id,session_data,expiry_time
    cat42,hello panda,2026-12-04T18:07:11+00:00

The ID comes back as a `session_id` cookie. If a random draw hits an
ID already in the file, the server simply draws again. Data may
contain commas (everything between the first and last comma is the
data) but not newlines — one line per session is the file's rule.
Sessions live for SESSION_LIFETIME_SECONDS (default 600 = 10
minutes; change SESSION_LIFETIME_SECONDS in app/config.py to make
it shorter or longer).

API #8: GET /sessions/data
Reads your `session_id` cookie, finds your line in the file, and
returns your data — with three other possible answers:
- no cookie            -> 400 (you sent no session ID)
- unknown ID           -> 404, and the useless cookie is deleted
- session expired      -> 410 Gone, the cookie is deleted, and the
                          expired line is removed from the file
Expiry is computed from the expiry_time field (no separate flag), and
the check happens here, at read time: a cookie still existing in
your browser does NOT mean the session is valid — the server's file
is the authority.

The session file (cookie_sessions.txt, next to the service; its
path is set in app/config.py) is deliberately a plain text file:
open it while you test and watch sessions appear and disappear. Real systems use a database
or Redis for this — the file is the same idea with the covers off.
"""
import random
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

from flask import Blueprint, current_app, jsonify, make_response, request

sessions_bp = Blueprint("sessions", __name__)

SESSION_COOKIE_NAME = "session_id"

# The animal pool: exactly 100 animals. Session IDs are one of these
# plus a number 1-100 (cat42, panda7, ...).
ANIMALS = [
    "cat", "dog", "panda", "giraffe", "hippo", "parrot", "elephant", "lion", "tiger", "zebra",
    "monkey", "bear", "wolf", "fox", "deer", "rabbit", "mouse", "horse", "cow", "pig",
    "sheep", "goat", "chicken", "duck", "frog", "snake", "turtle", "shark", "whale", "dolphin",
    "octopus", "crab", "bee", "ant", "butterfly", "spider", "eagle", "owl", "penguin", "koala",
    "kangaroo", "crocodile", "alligator", "cheetah", "leopard", "jaguar", "rhino", "buffalo", "camel", "donkey",
    "llama", "alpaca", "otter", "beaver", "raccoon", "skunk", "squirrel", "hedgehog", "porcupine", "mole",
    "bat", "rat", "hamster", "ferret", "mink", "lynx", "bobcat", "coyote", "jackal", "hyena",
    "gorilla", "chimpanzee", "baboon", "lemur", "sloth", "armadillo", "anteater", "platypus", "echidna", "wombat",
    "quokka", "meerkat", "mongoose", "badger", "wolverine", "moose", "elk", "bison", "yak", "reindeer",
    "walrus", "seal", "manatee", "narwhal", "orca", "squid", "jellyfish", "starfish", "seahorse", "clownfish",
]

# One lock for all session-file access: fine for a single-process
# learning service (real systems let the database handle this).
_lock = threading.Lock()


def _session_file() -> Path:
    return Path(current_app.config["SESSION_FILE"])


def _lifetime_seconds() -> int:
    return int(current_app.config["SESSION_LIFETIME_SECONDS"])


def _parse_line(line: str):
    """Parse `id,data,expiry` — data may contain commas, so split on
    the first comma (id) and the last comma (expiry)."""
    session_id, sep, rest = line.partition(",")
    data, sep2, expiry_raw = rest.rpartition(",")
    if not sep or not sep2 or not session_id:
        return None
    try:
        expiry = datetime.fromisoformat(expiry_raw)
    except ValueError:
        return None
    return session_id, data, expiry


def _read_sessions() -> dict:
    """Read the whole session file: {session_id: (data, expiry)}."""
    path = _session_file()
    sessions = {}
    if not path.exists():
        return sessions
    for line in path.read_text(encoding="utf-8").splitlines():
        parsed = _parse_line(line.strip())
        if parsed is not None:
            session_id, data, expiry = parsed
            sessions[session_id] = (data, expiry)
    return sessions


def _append_session(session_id: str, data: str, expiry: datetime) -> None:
    """Append one session record as a new line in the file."""
    path = _session_file()
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"{session_id},{data},{expiry.isoformat()}\n")


def _rewrite_sessions(sessions: dict) -> None:
    """Rewrite the file from the in-memory dict (used to purge a line)."""
    path = _session_file()
    lines = [f"{sid},{data},{expiry.isoformat()}" for sid, (data, expiry) in sessions.items()]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def _new_session_id(existing: dict) -> str:
    """Draw animal+number IDs until one is not already in the file."""
    while True:
        candidate = f"{random.choice(ANIMALS)}{random.randint(1, 100)}"
        if candidate not in existing:
            return candidate


def check_session(session_id: str):
    """Check a session ID for other APIs (used by /protected, API #15).

    Returns (status, data, expiry): status is "active", "unknown",
    or "expired". An expired session is purged from the file, same
    as in /sessions/data — the file only holds live sessions.
    """
    now = datetime.now(timezone.utc)
    with _lock:
        sessions = _read_sessions()
        entry = sessions.get(session_id)
        if entry is not None and entry[1] <= now:
            del sessions[session_id]
            _rewrite_sessions(sessions)
            return "expired", entry[0], entry[1]
    if entry is None:
        return "unknown", None, None
    return "active", entry[0], entry[1]


@sessions_bp.route("/sessions/create", methods=["GET"])
def create_session():
    """Create a session from the data you send; get the ID as a cookie."""
    data = request.args.get("data")
    if data is None or data == "":
        return (
            jsonify(
                error="send your session data as ?data=<text> (e.g. /sessions/create?data=hello)",
                service="panda",
                endpoint="/sessions/create",
            ),
            400,
        )
    if "\n" in data or "\r" in data:
        return (
            jsonify(
                error="session data must be a single line (the session file stores one line per session)",
                service="panda",
                endpoint="/sessions/create",
            ),
            400,
        )

    lifetime = _lifetime_seconds()
    expiry = datetime.now(timezone.utc) + timedelta(seconds=lifetime)
    with _lock:
        sessions = _read_sessions()
        session_id = _new_session_id(sessions)
        _append_session(session_id, data, expiry)

    response = make_response(
        jsonify(
            service="panda",
            endpoint="/sessions/create",
            message=(
                f"Session created: {session_id}. Your data is stored on the server; "
                "your cookie carries only the ID. Call /sessions/data to read it back."
            ),
            session_id=session_id,
            session_data=data,
            expires_at=expiry.isoformat(),
            expires_in_seconds=lifetime,
            cookie_set={"name": SESSION_COOKIE_NAME, "value": session_id, "max_age_seconds": lifetime},
        )
    )
    response.set_cookie(SESSION_COOKIE_NAME, session_id, max_age=lifetime, path="/")
    return response


@sessions_bp.route("/sessions/data", methods=["GET"])
def get_session_data():
    """Return the data behind your session cookie — or clean up if it's dead."""
    session_id = request.cookies.get(SESSION_COOKIE_NAME)
    if not session_id:
        return (
            jsonify(
                error="no session_id cookie arrived — create a session first with /sessions/create?data=<text>",
                service="panda",
                endpoint="/sessions/data",
                status="no_cookie",
            ),
            400,
        )

    now = datetime.now(timezone.utc)
    with _lock:
        sessions = _read_sessions()
        entry = sessions.get(session_id)
        expired = entry is not None and entry[1] <= now
        if expired:
            # Purge the dead line; the file only holds live sessions.
            del sessions[session_id]
            _rewrite_sessions(sessions)

    if entry is None:
        response = make_response(
            jsonify(
                error=f"unknown session '{session_id}' — no such line in the session file",
                service="panda",
                endpoint="/sessions/data",
                status="not_found",
                session_id=session_id,
                cookie_deleted=True,
            ),
            404,
        )
        response.set_cookie(SESSION_COOKIE_NAME, "", max_age=0, path="/")
        return response

    data, expiry = entry
    if expired:
        response = make_response(
            jsonify(
                error=f"session '{session_id}' expired at {expiry.isoformat()} — cookie deleted, session removed",
                service="panda",
                endpoint="/sessions/data",
                status="expired",
                session_id=session_id,
                expired_at=expiry.isoformat(),
                cookie_deleted=True,
            ),
            410,
        )
        response.set_cookie(SESSION_COOKIE_NAME, "", max_age=0, path="/")
        return response

    return jsonify(
        service="panda",
        endpoint="/sessions/data",
        message=f"Session {session_id} is active — here is your data.",
        status="active",
        session_id=session_id,
        session_data=data,
        expires_at=expiry.isoformat(),
        expires_in_seconds=int((expiry - now).total_seconds()),
    )
