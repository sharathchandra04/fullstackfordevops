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
- A JWT (coming later) is the opposite design: the token itself
  carries signed data, so any server can verify it without storage.

Same word "token", three very different machines. This API is the
bare metal: randomness, formatted.
"""
import uuid
from datetime import datetime, timezone

from flask import Blueprint, jsonify

tokens_bp = Blueprint("tokens", __name__)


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
