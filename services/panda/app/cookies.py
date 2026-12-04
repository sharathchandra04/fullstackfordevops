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

API #4: GET /cookies/counter-expiring
The same counter, but the cookie dies quickly — and unpredictably.
Every call still adds or updates the cookie, with a fresh Max-Age
chosen at random between 60 and 300 seconds (1–5 minutes). The
expiry is *sliding*: keep calling and the count keeps climbing (each
call re-rolls the lifetime); stop calling and the cookie expires
whenever its current random deadline passes, so the next call starts
again at 1. The response reports `expires_in_seconds` and
`expires_at`, so you can see the draw and watch the deadline. This
is how real "remember me for a while" and idle-timeout behavior
works: activity extends the session, inactivity ends it.

API #5: GET /cookies/ensure-preference
An API that adds a cookie only when it is needed. It ensures the
`preference` cookie exists with the hardcoded value `movie_gossip`:
- cookie missing        -> sets it            (action: "added")
- cookie present, wrong -> sets it back       (action: "restored")
- cookie present, right -> sets nothing       (action: "already_present")
Built for browser testing: open devtools, delete the `preference`
cookie or edit its value, call again, and watch the server put it
back. The cookie is deliberately NOT HttpOnly, so learners can
inspect and edit it from the browser side. The lesson: a server
decides per-request whether to send Set-Cookie at all — cookies are
a negotiation, not a one-time stamp.

API #6: GET /cookies/action?action=create|delete
One API, two actions, chosen by the `action` URL parameter:
- action=create: adds a new cookie with a random name (treat_XXXXXX)
  and a random value. Call it repeatedly and watch cookies pile up.
- action=delete: picks ONE cookie at random from all the cookies the
  client sent and deletes it — by re-sending it with Max-Age=0,
  which is how cookie deletion actually works (there is no "delete"
  command; an already-expired cookie is the delete). Any cookie can
  be picked, including `visits` or `preference` from APIs #3/#5 —
  and those APIs will happily recreate them on their next call.
- anything else (or no action): 400, no cookie touched.
The response lists `cookies_present` — every cookie name the client
sent — so you can see the exact list the random pick came from. The
lesson: a server can only act on cookies the client chooses to send,
and deletion is just an expiry in the past.
"""
from datetime import datetime, timedelta, timezone
import random

from flask import Blueprint, jsonify, make_response, request

cookies_bp = Blueprint("cookies", __name__)

COOKIE_NAME = "visits"
COOKIE_MAX_AGE = 60 * 60 * 24 * 30  # 30 days — persistent, not session

SHORT_COOKIE_NAME = "visits_short"
SHORT_MIN_SECONDS = 60   # 1 minute
SHORT_MAX_SECONDS = 300  # 5 minutes

PREFERENCE_COOKIE_NAME = "preference"
PREFERENCE_VALUE = "movie_gossip"  # hardcoded — not configurable by request
PREFERENCE_MAX_AGE = 60 * 60 * 24 * 30  # 30 days, like the long counter

TREAT_COOKIE_PREFIX = "treat_"
TREAT_MAX_AGE = 60 * 60 * 24 * 30  # 30 days
VALID_ACTIONS = ("create", "delete")


def _parse_visits(raw):
    """Return (count, was_invalid) for a raw visits-cookie value."""
    if raw is None:
        return 0, False
    try:
        count = int(raw)
    except (TypeError, ValueError):
        return 0, True
    if count < 0:
        return 0, True
    return count, False


def _next_count(cookie_name):
    """Read the counter cookie and return (visits, previous, was_invalid)."""
    previous, was_invalid = _parse_visits(request.cookies.get(cookie_name))
    return previous + 1, previous, was_invalid


@cookies_bp.route("/cookies/counter", methods=["GET"])
def cookie_counter():
    """Count visits via a cookie the server updates on every call."""
    visits, previous, was_invalid = _next_count(COOKIE_NAME)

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


def _random_lifetime_seconds():
    """Draw this cookie's lifetime: a random 60–300 seconds (1–5 minutes)."""
    return random.randint(SHORT_MIN_SECONDS, SHORT_MAX_SECONDS)


@cookies_bp.route("/cookies/counter-expiring", methods=["GET"])
def cookie_counter_expiring():
    """Count visits via a short-lived cookie with a random 1–5 minute life.

    Every call re-sets the cookie with a freshly drawn random Max-Age
    (sliding expiration): keep calling to keep counting; pause past
    the current deadline and the cookie is gone, so the count
    restarts at 1.
    """
    max_age = _random_lifetime_seconds()
    visits, previous, was_invalid = _next_count(SHORT_COOKIE_NAME)
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=max_age)
    minutes, seconds = divmod(max_age, 60)
    lifetime_text = f"{minutes} minute(s) {seconds} second(s)" if seconds else f"{minutes} minute(s)"

    if was_invalid:
        message = (
            "Your visits_short cookie was not a valid number, so I restarted "
            "the count. Cookies are client-controlled — never trust them."
        )
    elif visits == 1:
        message = (
            f"Welcome! Visit 1 — this cookie got a random lifetime of "
            f"{lifetime_text}; call again before it expires to keep counting."
        )
    else:
        message = (
            f"Welcome back! Visit number {visits} — new random lifetime: "
            f"{lifetime_text} from now."
        )

    response = make_response(
        jsonify(
            service="panda",
            endpoint="/cookies/counter-expiring",
            message=message,
            visits=visits,
            previous_visits=previous,
            cookie_received=SHORT_COOKIE_NAME in request.cookies,
            cookie_was_invalid=was_invalid,
            expires_in_seconds=max_age,
            expires_at=expires_at.isoformat(),
            expiration="sliding — every call re-rolls a random 1-5 minute lifetime",
            cookie_set={"name": SHORT_COOKIE_NAME, "value": str(visits), "max_age_seconds": max_age},
        )
    )
    # Every call adds or updates the cookie — with a fresh, random life.
    response.set_cookie(SHORT_COOKIE_NAME, str(visits), max_age=max_age, path="/")
    return response


@cookies_bp.route("/cookies/ensure-preference", methods=["GET"])
def ensure_preference():
    """Add the `preference` cookie only when it is missing or wrong.

    The ensured value is hardcoded to "movie_gossip" — the request
    cannot change it. Delete the cookie in your browser (or edit its
    value) and call again: the server notices and puts it back. Call
    with the cookie intact and the response carries no Set-Cookie
    header at all.
    """
    expected = PREFERENCE_VALUE
    found = request.cookies.get(PREFERENCE_COOKIE_NAME)

    if found is None:
        action = "added"
        message = (
            f"No '{PREFERENCE_COOKIE_NAME}' cookie arrived, so I added it: "
            f"{PREFERENCE_COOKIE_NAME}={expected}."
        )
    elif found != expected:
        action = "restored"
        message = (
            f"Your '{PREFERENCE_COOKIE_NAME}' cookie said '{found}', not "
            f"'{expected}', so I set it back. Delete it or edit it in "
            "your browser and call again to watch me restore it."
        )
    else:
        action = "already_present"
        message = (
            f"Your '{PREFERENCE_COOKIE_NAME}' cookie is already "
            f"'{expected}' — nothing to add, so this response sets no cookie."
        )

    response = make_response(
        jsonify(
            service="panda",
            endpoint="/cookies/ensure-preference",
            message=message,
            action=action,
            cookie_name=PREFERENCE_COOKIE_NAME,
            cookie_present_before=found is not None,
            found_value=found,
            ensured_value=expected,
            cookie_set=(
                {"name": PREFERENCE_COOKIE_NAME, "value": expected, "max_age_seconds": PREFERENCE_MAX_AGE}
                if action != "already_present"
                else None
            ),
        )
    )
    if action != "already_present":
        # Deliberately not HttpOnly: learners can inspect/edit it in devtools.
        response.set_cookie(
            PREFERENCE_COOKIE_NAME, expected, max_age=PREFERENCE_MAX_AGE, path="/", httponly=False
        )
    return response


def _random_treat_cookie():
    """A fresh cookie: random name (treat_XXXXXX), random hex value."""
    name = TREAT_COOKIE_PREFIX + "".join(random.choices("0123456789", k=6))
    value = "".join(random.choices("0123456789abcdef", k=8))
    return name, value


def _random_cookie_to_delete(cookie_names):
    """Pick one cookie name at random from the client's cookie list."""
    return random.choice(cookie_names)


@cookies_bp.route("/cookies/action", methods=["GET"])
def cookie_action():
    """Create a cookie, or delete a random one — chosen by ?action=.

    action=create adds a new randomly-named cookie. action=delete
    picks one cookie at random from everything the client sent and
    deletes it by re-sending it with Max-Age=0.
    """
    action = request.args.get("action")
    cookies_present = sorted(request.cookies.keys())

    if action not in VALID_ACTIONS:
        return (
            jsonify(
                error="action must be 'create' or 'delete' (e.g. /cookies/action?action=create)",
                service="panda",
                endpoint="/cookies/action",
                cookies_present=cookies_present,
            ),
            400,
        )

    if action == "create":
        name, value = _random_treat_cookie()
        response = make_response(
            jsonify(
                service="panda",
                endpoint="/cookies/action",
                action="create",
                message=f"Created cookie {name}={value}. Call action=create again to add another.",
                created_cookie={"name": name, "value": value, "max_age_seconds": TREAT_MAX_AGE},
                deleted_cookie=None,
                cookies_present=cookies_present,
            )
        )
        response.set_cookie(name, value, max_age=TREAT_MAX_AGE, path="/")
        return response

    # action == "delete"
    if not cookies_present:
        return jsonify(
            service="panda",
            endpoint="/cookies/action",
            action="delete",
            message="No cookies arrived with your request, so there is nothing to delete. Try action=create first.",
            created_cookie=None,
            deleted_cookie=None,
            cookies_present=[],
        )

    victim = _random_cookie_to_delete(cookies_present)
    response = make_response(
        jsonify(
            service="panda",
            endpoint="/cookies/action",
            action="delete",
            message=(
                f"Randomly picked '{victim}' from your {len(cookies_present)} cookie(s) and deleted it "
                "(re-sent with Max-Age=0 — an already-expired cookie is how deletion works)."
            ),
            created_cookie=None,
            deleted_cookie=victim,
            cookies_present=cookies_present,
        )
    )
    # Deletion = the same cookie name/path, already expired.
    response.set_cookie(victim, "", max_age=0, path="/")
    return response
