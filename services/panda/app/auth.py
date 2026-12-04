"""Auth APIs — login and JWT-protected profile.

Users live in userdatabase.txt (see that file for its format and
its plain-text-password warning). Login checks a username/password
pair against that file and answers with a JWT; the profile API
verifies the JWT and returns the user's public fields.

What a JWT is
-------------
A JWT (JSON Web Token) is three base64url-encoded parts joined by
dots:

    header.payload.signature
    eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhcmp1biIs... .<signature>

- header:    {"alg": "HS256", "typ": "JWT"} — how it was signed.
- payload:   the claims — here sub (username), iat (issued at),
             exp (expires at). Anyone can READ the payload:
             base64 is an encoding, not encryption. Never put
             secrets in a JWT payload.
- signature: HMAC-SHA256 of "header.payload" using a secret only
             the server knows. Change one character of the payload
             and the signature no longer matches — that is what
             makes the token trustworthy without any server storage.

Compare with token sessions (APIs #10-#12): those needed
token_sessions.txt to verify anything. A JWT verifies itself —
signature plus expiry travel inside the token. The trade-off: a
JWT cannot be revoked before it expires (there is no server list
to delete it from), which is why JWT lifetimes are short.

This file builds and verifies JWTs by hand with the Python
standard library (hmac, hashlib, base64, json) so every step is
visible. Real projects usually use a JWT library; the machine
underneath is exactly this.

API #13: POST /auth/login  {"username": "...", "password": "..."}
Checks the pair against userdatabase.txt. Success -> 200 with the
JWT. Wrong password OR unknown user -> the same 401 "invalid
username or password", so nobody can probe which usernames exist.
Login is a POST with a JSON body, never a GET: passwords in URLs
end up in server logs and browser history.

API #14: GET /auth/profile  (Authorization: Bearer <jwt>)
Verifies the JWT (structure, signature, expiry — in that order),
takes the username from the sub claim, and returns the user's
fields from userdatabase.txt EXCEPT username and password:
first_name, last_name, address, city, hobbies. Every failure is a
401 whose status names the cause: no_token, malformed_token,
bad_signature, expired_token, unknown_user.
"""
import base64
import hashlib
import hmac
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request

auth_bp = Blueprint("auth", __name__)

USER_FIELDS = ("username", "password", "first_name", "last_name", "address", "city", "hobbies")


def _read_users() -> dict:
    """Read userdatabase.txt into {username: {field: value, ...}}.

    Lines starting with # are comments. Hobbies become a list.
    Malformed lines are skipped, never crash the read.
    """
    path = Path(current_app.config["USER_DATABASE_FILE"])
    users = {}
    if not path.exists():
        return users
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) != len(USER_FIELDS):
            continue
        record = dict(zip(USER_FIELDS, parts))
        record["hobbies"] = [h for h in record["hobbies"].split(";") if h]
        users[record["username"]] = record
    return users


def _b64url_encode(raw: bytes) -> str:
    """Base64url-encode without padding — the JWT text encoding."""
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(text: str) -> bytes:
    """Decode base64url text (padding is added back first)."""
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + padding)


def _sign(signing_input: str) -> str:
    """HS256 signature: HMAC-SHA256 of the input, keyed by the secret."""
    secret = current_app.config["JWT_SECRET"].encode("utf-8")
    digest = hmac.new(secret, signing_input.encode("ascii"), hashlib.sha256).digest()
    return _b64url_encode(digest)


def make_jwt(username: str) -> str:
    """Build a signed JWT for this username: header.payload.signature."""
    now = int(time.time())
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": username,
        "iat": now,
        "exp": now + int(current_app.config["JWT_LIFETIME_SECONDS"]),
    }
    signing_input = (
        _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
        + "."
        + _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    )
    return signing_input + "." + _sign(signing_input)


def verify_jwt(token: str):
    """Verify a JWT. Returns (payload, None) or (None, failure_status).

    Checks run in a deliberate order: structure first, then the
    signature (a forged token learns nothing, not even whether it
    would have been expired), then expiry.
    """
    parts = token.split(".")
    if len(parts) != 3:
        return None, "malformed_token"
    header_b64, payload_b64, signature = parts
    try:
        header = json.loads(_b64url_decode(header_b64))
    except Exception:
        return None, "malformed_token"
    if header.get("alg") != "HS256":
        # Refuse anything else — including "none", the classic
        # algorithm-confusion attack.
        return None, "malformed_token"
    expected_signature = _sign(header_b64 + "." + payload_b64)
    if not hmac.compare_digest(expected_signature, signature):
        return None, "bad_signature"
    try:
        payload = json.loads(_b64url_decode(payload_b64))
    except Exception:
        return None, "malformed_token"
    exp = payload.get("exp")
    if not isinstance(exp, int):
        return None, "malformed_token"
    if int(time.time()) >= exp:
        return None, "expired_token"
    return payload, None


def _unauthorized(status: str, message: str, endpoint: str):
    return (
        jsonify(error=message, service="panda", endpoint=endpoint, status=status),
        401,
    )


@auth_bp.route("/auth/login", methods=["POST"])
def login():
    """Check username/password against userdatabase.txt; issue a JWT."""
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return (
            jsonify(
                error='send a JSON body like {"username": "arjun", "password": "arjun123"}',
                service="panda",
                endpoint="/auth/login",
            ),
            400,
        )
    username = body.get("username")
    password = body.get("password")
    if not isinstance(username, str) or not username or not isinstance(password, str) or not password:
        return (
            jsonify(
                error="both username and password are required",
                service="panda",
                endpoint="/auth/login",
            ),
            400,
        )

    user = _read_users().get(username)
    # One message for both failures: never reveal whether the
    # username exists. compare_digest avoids timing leaks.
    if user is None or not hmac.compare_digest(user["password"], password):
        return _unauthorized(
            "invalid_credentials",
            "invalid username or password",
            "/auth/login",
        )

    lifetime = int(current_app.config["JWT_LIFETIME_SECONDS"])
    expires_at = datetime.fromtimestamp(int(time.time()) + lifetime, tz=timezone.utc)
    return jsonify(
        service="panda",
        endpoint="/auth/login",
        message=(
            f"Welcome, {user['first_name']}. Here is your JWT — it expires in "
            f"{lifetime} seconds. Send it as Authorization: Bearer <token> to /auth/profile."
        ),
        token=make_jwt(username),
        token_type="Bearer",
        expires_at=expires_at.isoformat(),
        expires_in_seconds=lifetime,
    )


@auth_bp.route("/auth/profile", methods=["GET"])
def profile():
    """Verify the JWT in the Authorization header; return the profile."""
    header = request.headers.get("Authorization", "")
    parts = header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return _unauthorized(
            "no_token",
            "send your JWT as a header: Authorization: Bearer <token> (log in at POST /auth/login first)",
            "/auth/profile",
        )

    payload, failure = verify_jwt(parts[1])
    if failure is not None:
        messages = {
            "malformed_token": "that token is not a well-formed HS256 JWT",
            "bad_signature": "the token's signature does not match — it was tampered with or signed by someone else",
            "expired_token": "the token has expired — log in again for a fresh one",
        }
        return _unauthorized(failure, messages[failure], "/auth/profile")

    user = _read_users().get(payload.get("sub", ""))
    if user is None:
        return _unauthorized(
            "unknown_user",
            "the token is valid, but its user no longer exists in userdatabase.txt",
            "/auth/profile",
        )

    return jsonify(
        service="panda",
        endpoint="/auth/profile",
        message="JWT verified — here is your profile (username and password are never sent back).",
        status="active",
        first_name=user["first_name"],
        last_name=user["last_name"],
        address=user["address"],
        city=user["city"],
        hobbies=user["hobbies"],
        token_expires_at=datetime.fromtimestamp(payload["exp"], tz=timezone.utc).isoformat(),
        token_expires_in_seconds=payload["exp"] - int(time.time()),
    )
