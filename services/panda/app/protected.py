"""Protected data APIs — one payload, three different guards.

Everything before this file created credentials: cookie sessions
(APIs #7/#8), UUID token sessions (APIs #10-#12), and JWTs (APIs
#13/#14). These three APIs are what the credentials are FOR: each
one returns the same hardcoded details from data.txt, and each one
accepts exactly one kind of credential:

API #15: GET /protected/by-cookie-session
Guard: the `session_id` cookie from /sessions/create. Browsers and
curl cookie jars send cookies automatically — you never type it.

API #16: GET /protected/by-uuid-token?token=<token>
Guard: a UUID token from /token-sessions/create, sent in the URL.
The token means nothing by itself; the server checks it against
token_sessions.txt, exactly like API #11.

API #17: GET /protected/by-jwt   (Authorization: Bearer <jwt>)
Guard: a JWT from POST /auth/login. No file is consulted — the
token verifies itself (structure, signature, expiry), exactly
like API #14.

Every success response says which guard let you in, in the
`protected_by` field, and includes the data from data.txt. Every
failure is a 401 Unauthorized whose body names the guard, says
what went wrong (`status`), and explains how to get access
(`how_to_get_access`). The three guards are NOT interchangeable:
a JWT does not open the token API, a UUID token does not open the
JWT API, and neither opens the cookie API — try it and watch the
401s. One payload, three locks, three different keys.
"""
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request

from .auth import verify_jwt
from .sessions import SESSION_COOKIE_NAME, check_session
from .tokens import check_token_session

protected_bp = Blueprint("protected", __name__)


def _read_data() -> dict:
    """Read data.txt into a dict: one `name=value` per line.

    Lines starting with # are comments. The file is read on every
    request, so editing data.txt changes the answers immediately —
    same read-it-fresh pattern as userdatabase.txt.
    """
    path = Path(current_app.config["DATA_FILE"])
    data = {}
    if not path.exists():
        return data
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, sep, value = line.partition("=")
        if sep:
            data[name.strip()] = value.strip()
    return data


def _authorized(endpoint: str, protected_by: str, message: str, credential: dict):
    """The 200 answer: the data, plus which guard let the caller in."""
    return jsonify(
        service="panda",
        endpoint=endpoint,
        status="authorized",
        protected_by=protected_by,
        message=message,
        credential=credential,
        data=_read_data(),
    )


def _unauthorized(endpoint: str, protected_by: str, status: str, error: str, how: str):
    """The 401 answer: what guard this is, what failed, how to get in."""
    return (
        jsonify(
            error=error,
            service="panda",
            endpoint=endpoint,
            status=status,
            protected_by=protected_by,
            how_to_get_access=how,
        ),
        401,
    )


@protected_bp.route("/protected/by-cookie-session", methods=["GET"])
def protected_by_cookie_session():
    """API #15: data.txt, guarded by the session_id cookie."""
    endpoint = "/protected/by-cookie-session"
    protected_by = "cookie session (session_id cookie)"
    how = (
        "Create a session first: GET /sessions/create?data=<text> — the "
        "session_id cookie it sets is what this API checks. Browsers and "
        "curl cookie jars (-c/-b) then send the cookie automatically."
    )
    session_id = request.cookies.get(SESSION_COOKIE_NAME)
    if not session_id:
        return _unauthorized(
            endpoint,
            protected_by,
            "no_cookie",
            "Unauthorized — this API is protected by a cookie session, "
            "and no session_id cookie arrived with your request.",
            how,
        )
    status, _session_data, expiry = check_session(session_id)
    if status == "unknown":
        return _unauthorized(
            endpoint,
            protected_by,
            "unknown_session",
            f"Unauthorized — session '{session_id}' is not in the server's "
            "session file. It was never created here, or it already expired "
            "and was removed.",
            how,
        )
    if status == "expired":
        return _unauthorized(
            endpoint,
            protected_by,
            "expired_session",
            f"Unauthorized — session '{session_id}' expired at "
            f"{expiry.isoformat()} and has been removed.",
            how,
        )
    return _authorized(
        endpoint,
        protected_by,
        "Your cookie session was accepted — the server found your "
        "session_id in its session file. Here is the protected data.",
        {"type": "cookie", "name": SESSION_COOKIE_NAME, "session_id": session_id},
    )


@protected_bp.route("/protected/by-uuid-token", methods=["GET"])
def protected_by_uuid_token():
    """API #16: data.txt, guarded by a UUID token session token."""
    endpoint = "/protected/by-uuid-token"
    protected_by = "UUID token session (token in URL)"
    how = (
        "Create a token session first: GET /token-sessions/create?data=<text> "
        "returns a UUID token — then call this API as "
        "/protected/by-uuid-token?token=<your token>."
    )
    token = request.args.get("token")
    if not token:
        return _unauthorized(
            endpoint,
            protected_by,
            "no_token",
            "Unauthorized — this API is protected by a UUID token, and no "
            "token arrived in the URL.",
            how,
        )
    status, _session_data, expiry = check_token_session(token)
    if status == "unknown":
        return _unauthorized(
            endpoint,
            protected_by,
            "unknown_token",
            "Unauthorized — that token is not in token_sessions.txt. A UUID "
            "from /tokens/generate cannot work here: it was never stored. "
            "Only tokens from /token-sessions/create are.",
            how,
        )
    if status == "expired":
        return _unauthorized(
            endpoint,
            protected_by,
            "expired_token",
            f"Unauthorized — this token expired at {expiry.isoformat()} and "
            "has been removed.",
            how,
        )
    return _authorized(
        endpoint,
        protected_by,
        "Your UUID token was accepted — the server found it in "
        "token_sessions.txt. Here is the protected data.",
        {"type": "uuid_token", "token": token, "presented_via": "url"},
    )


@protected_bp.route("/protected/by-jwt", methods=["GET"])
def protected_by_jwt():
    """API #17: data.txt, guarded by a JWT bearer token."""
    endpoint = "/protected/by-jwt"
    protected_by = "JWT bearer token (Authorization header)"
    how = (
        "Log in first: POST /auth/login with a JSON username/password "
        "returns a JWT — then send it as the header "
        "Authorization: Bearer <token>. Tokens live 3 minutes."
    )
    header = request.headers.get("Authorization", "")
    parts = header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return _unauthorized(
            endpoint,
            protected_by,
            "no_token",
            "Unauthorized — this API is protected by a JWT bearer token, "
            "and no Authorization: Bearer <token> header arrived.",
            how,
        )
    payload, failure = verify_jwt(parts[1])
    if failure is not None:
        messages = {
            "malformed_token": (
                "Unauthorized — that is not a well-formed HS256 JWT. "
                "A UUID token is not a JWT: JWTs have three parts "
                "(header.payload.signature) and are issued by /auth/login."
            ),
            "bad_signature": (
                "Unauthorized — the JWT's signature does not match. It was "
                "tampered with, or signed with a different secret."
            ),
            "expired_token": (
                "Unauthorized — the JWT has expired. Log in again for a "
                "fresh one."
            ),
        }
        return _unauthorized(endpoint, protected_by, failure, messages[failure], how)
    return _authorized(
        endpoint,
        protected_by,
        "Your JWT was accepted — it verified itself (signature + expiry), "
        "with no server-side lookup. Here is the protected data.",
        {"type": "jwt", "authenticated_user": payload.get("sub")},
    )
