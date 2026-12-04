"""Cookie APIs — the server remembers you through a cookie.

API #3: GET /cookies/counter
HTTP itself is stateless: the server forgets you between requests.
Cookies are how a server asks the client to remember. /cookies/counter
reads the `visits` cookie your client sends, adds one, and sends the
new value back in a `Set-Cookie` header — every call adds or updates
the cookie. Call it repeatedly with a cookie jar (`curl -c jar -b jar`)
and watch the count climb; call it without one and every visit is
visit number 1, because the server has no memory of its own.

Two lessons hide in this small API:
- The cookie is persistent (`Max-Age` set), so the count survives a
  browser restart. A cookie with no Max-Age/Expires is a *session*
  cookie and dies when the browser closes.
- Cookie values are client-controlled and untrusted. Send
  `visits=banana` and the counter restarts at 1 — a server must
  always validate what a cookie claims.
"""
from flask import Blueprint, jsonify, make_response, request

cookies_bp = Blueprint("cookies", __name__)

COOKIE_NAME = "visits"
COOKIE_MAX_AGE = 60 * 60 * 24 * 30  # 30 days — persistent, not session


def _parse_visits(raw):
    """Return (count, was_invalid) for a raw `visits` cookie value."""
    if raw is None:
        return 0, False
    try:
        count = int(raw)
    except (TypeError, ValueError):
        return 0, True
    if count < 0:
        return 0, True
    return count, False


@cookies_bp.route("/cookies/counter", methods=["GET"])
def cookie_counter():
    """Count visits via a cookie the server updates on every call."""
    previous, was_invalid = _parse_visits(request.cookies.get(COOKIE_NAME))
    visits = previous + 1

    if was_invalid:
        message = (
            "Your visits cookie was not a valid number, so I restarted "
            "the count. Cookies are client-controlled — never trust them."
        )
    elif visits == 1:
        message = "Welcome! This is your first visit — I set a cookie to remember you."
    else:
        message = f"Welcome back! This is visit number {visits}."

    response = make_response(
        jsonify(
            service="panda",
            endpoint="/cookies/counter",
            message=message,
            visits=visits,
            previous_visits=previous,
            cookie_received=COOKIE_NAME in request.cookies,
            cookie_was_invalid=was_invalid,
            cookie_set={"name": COOKIE_NAME, "value": str(visits), "max_age_seconds": COOKIE_MAX_AGE},
        )
    )
    # Every call adds or updates the cookie — that is the whole API.
    response.set_cookie(COOKIE_NAME, str(visits), max_age=COOKIE_MAX_AGE, path="/")
    return response
