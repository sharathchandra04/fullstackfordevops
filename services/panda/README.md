# Panda 🐼

The first microservice in the **fullstackfordevops** cluster. Panda is a
Flask service built one API at a time so DevOps learners can execute each
API and see exactly how a web server behaves — requests, responses,
cookies, tokens, and JWTs.

## APIs

| # | API | Auth | What it teaches |
|---|---|---|---|
| 1 | `GET /public-api` | none — public | A public API answers every caller the same way; no token, no cookie, no login |
| 2 | `/echo` (GET/POST/PUT/PATCH/DELETE) | none — public | Exactly what the server receives: method, query, headers, cookies, body, client IP |
| 3 | `GET /cookies/counter` | none — public | Stateless HTTP + cookies: the server reads your `visits` cookie, adds one, and sets it back on every call |
| 4 | `GET /cookies/counter-expiring` | none — public | Short-lived cookie with a **random** 1–5 minute lifetime, re-rolled on every call: keep calling to keep counting, pause and the cookie dies |
| 5 | `GET /cookies/ensure-preference` | none — public | Adds the `preference` cookie (hardcoded value `movie_gossip`) only when missing or changed — delete/edit it in the browser and watch the server restore it |
| 6 | `GET /cookies/action?action=create\|delete` | none — public | `create` adds a randomly-named cookie; `delete` removes one cookie chosen at random from all cookies you sent |
| 7 | `GET /sessions/create?data=<text>` | none — public | Creates a server-side session: your data is stored in a file, you get a random animal session ID (`cat42`) as a cookie |
| 8 | `GET /sessions/data` | `session_id` cookie | Returns your session data; if the session expired, deletes your cookie and removes the session |
| 9 | `GET /tokens/generate` | none — public | Generates a random UUID token — opaque, containing nothing: no user, no expiry, no signature |
| 10 | `GET /token-sessions/create?data=<text>` | none — public | Creates a token session: your data is stored server-side, you get a UUID token to carry yourself |
| 11 | `GET /token-sessions/data-by-url?token=<token>` | token in URL | Returns your token-session data; expired/unknown tokens get `401` |
| 12 | `GET /token-sessions/data-by-header` | `Authorization: Bearer` header | Same as #11, with the token presented in the header — the standard API way |

### API #1: `GET /public-api`

```bash
curl http://localhost:5000/public-api
```

```json
{
  "message": "Hi, I'm a public API. You can call me without any authentication.",
  "service": "panda",
  "endpoint": "/public-api",
  "authentication_required": false
}
```

Try it with `curl -v` and notice: no `Authorization` header is sent, no
cookie is set, and the response is identical for every caller. That
sameness *is* the lesson — later APIs (protected, cookie, and token APIs)
will contrast with this one.

### API #2: `/echo`

The server reflects your request back as JSON — method, path, query
parameters, headers, cookies, body, client IP, and `X-Forwarded-For`:

```bash
curl "http://localhost:5000/echo?animal=panda" -H "X-Custom: hello" -b "visitor=abc123"
curl -X POST http://localhost:5000/echo -H "Content-Type: application/json" -d '{"flavor":"bamboo"}'
```

Change one thing at a time — method, a header, a cookie, the body — and
watch the reflection change. This is how you learn what a web server
actually receives, including how proxies alter the picture
(`forwarded_for` vs `client_ip`).

### API #3: `GET /cookies/counter`

HTTP is stateless — the server forgets you between requests. This API
remembers you through a cookie: it reads your `visits` cookie, adds
one, and sends the new value back in a `Set-Cookie` header on **every
call**. Use a cookie jar so curl stores and resends the cookie:

```bash
curl -c jar.txt -b jar.txt http://localhost:5000/cookies/counter   # visits: 1
curl -c jar.txt -b jar.txt http://localhost:5000/cookies/counter   # visits: 2
curl -c jar.txt -b jar.txt http://localhost:5000/cookies/counter   # visits: 3
```

Things to notice:

- Call it *without* `-c/-b` and every visit is visit 1 — the server
  has no memory of its own; the cookie **is** the memory.
- The cookie carries `Max-Age` (30 days), so it is *persistent* and
  survives a browser restart. No `Max-Age`/`Expires` would make it a
  *session* cookie that dies when the browser closes.
- Tamper with it — `curl -b "visits=banana" ...` — and the counter
  restarts at 1 with `cookie_was_invalid: true`. Cookie values are
  client-controlled; a server must never trust them blindly.

### API #4: `GET /cookies/counter-expiring`

The same counter with a short-lived cookie whose lifetime is chosen
**at random on every call** — somewhere between 60 and 300 seconds
(1–5 minutes). Every call still adds or updates the cookie
(`visits_short`), with a freshly drawn `Max-Age`:

```bash
curl -c jar.txt -b jar.txt http://localhost:5000/cookies/counter-expiring  # visits: 1, expires_in_seconds: 213
curl -c jar.txt -b jar.txt http://localhost:5000/cookies/counter-expiring  # visits: 2, expires_in_seconds: 87
# stop calling until the current deadline passes…
curl -c jar.txt -b jar.txt http://localhost:5000/cookies/counter-expiring  # visits: 1 — cookie expired
```

The expiry is **sliding and re-rolled**: each call resets the clock
with a new random lifetime (the response shows `expires_in_seconds`
and `expires_at`), so activity keeps the count alive and inactivity
ends it — at a moment you cannot predict exactly, only bound. That
is how idle-session timeouts feel in real systems. Compare with API
#3's 30-day cookie, which effectively never dies on human
timescales.

### API #5: `GET /cookies/ensure-preference`

An API that adds a cookie **only when it is needed**. It ensures the
`preference` cookie holds the hardcoded value `movie_gossip` — the
request cannot configure it:

| Situation | `action` | Set-Cookie sent? |
|---|---|---|
| Cookie missing | `added` | yes |
| Cookie present, wrong value | `restored` | yes |
| Cookie present, correct | `already_present` | **no** |

Built for browser testing: open devtools → Application → Cookies,
delete `preference` or edit its value, reload the API, and watch the
server put it back. The cookie is deliberately **not** `HttpOnly`, so
you can inspect and edit it from the browser side. The lesson: a
server decides per-request whether to send `Set-Cookie` at all —
cookies are a negotiation, not a one-time stamp.

```bash
curl -c jar.txt -b jar.txt http://localhost:5000/cookies/ensure-preference   # added
curl -c jar.txt -b jar.txt http://localhost:5000/cookies/ensure-preference   # already_present, no Set-Cookie
curl -b "preference=sports" http://localhost:5000/cookies/ensure-preference  # restored
```

### API #6: `GET /cookies/action?action=create|delete`

One API, two actions, chosen by the `action` URL parameter:

- **`action=create`** — adds a new cookie with a random name
  (`treat_310803`) and a random value. Call it repeatedly and watch
  cookies pile up in your jar.
- **`action=delete`** — picks **one cookie at random** from all the
  cookies your client sent and deletes it. Any cookie can be picked —
  including `visits` (API #3) or `preference` (API #5), which those
  APIs will recreate on their next call.
- **anything else** — `400`, no cookie touched.

```bash
curl -c jar.txt -b jar.txt "http://localhost:5000/cookies/action?action=create"
curl -c jar.txt -b jar.txt "http://localhost:5000/cookies/action?action=create"
curl -c jar.txt -b jar.txt "http://localhost:5000/cookies/action?action=delete"  # one random cookie gone
```

The response lists `cookies_present` — every cookie name your client
sent — so you can see the exact list the random pick came from. The
lesson: there is no "delete" command in HTTP cookies. Deletion is
the same cookie name and path re-sent with `Max-Age=0` — an
already-expired cookie. And a server can only delete cookies the
client actually sent it.

### API #7: `GET /sessions/create?data=<text>`

Creates a **server-side session**. You send some data; the server
generates a random session ID — an animal name plus a number 1–100
(`cat42`, `wolf84`), drawn from a pool of 100 animals — appends one
line to the session file, and sends the ID back as a `session_id`
cookie:

```bash
curl -c jar.txt -b jar.txt "http://localhost:5000/sessions/create?data=hello%20panda"
```

The session file (`cookie_sessions.txt`, next to the service) holds one
line per session — `session_id,session_data,expiry_time`:

```
wolf84,hello panda,2026-12-04T23:09:45+00:00
beaver12,a,b,c,2026-12-04T23:09:45+00:00
```

Open the file while you test and watch sessions appear. Details:
data may contain commas (everything between the first and last comma
is the data) but not newlines; if a random ID collides with an
existing one, the server draws again; sessions live 10 minutes by
default (change `SESSION_LIFETIME_SECONDS` in `app/config.py` —
try `30` to watch expiry happen fast).

### API #8: `GET /sessions/data`

Reads your `session_id` cookie, finds your line in the file, and
returns your data:

```bash
curl -b jar.txt http://localhost:5000/sessions/data
```

| Situation | Result |
|---|---|
| Session active | `200` — your data, plus `expires_at` and seconds remaining |
| No `session_id` cookie | `400` — create a session first |
| Unknown session ID | `404` — and the useless cookie is deleted |
| Session expired | `410 Gone` — cookie deleted, expired line removed from the file |

The lesson: **a cookie existing in your browser does not mean the
session is valid.** The server's file is the authority — expiry is
checked at read time, and the server can revoke a session whenever
it wants. That is the whole reason real login systems keep session
data server-side and put only an ID in the cookie.

### API #9: `GET /tokens/generate`

Generates a token that contains **nothing**: a random UUID
(version 4), like `827560b0-0916-423c-b1a1-c338e2ad8e74`. No user,
no expiry, no permissions, no signature — 122 bits of randomness in
a standard shape.

```bash
curl http://localhost:5000/tokens/generate
```

This is an **opaque token**: it means nothing by itself. A server
can only use such a token if it stored a copy at issue time — and
this API stores nothing, so its tokens cannot be verified later.
They are deliberately useless, and the uselessness is the lesson:
session IDs (APIs #7/#8) are opaque too, but Panda *stores* them in
`cookie_sessions.txt`, which is what makes them work. A JWT is the opposite
design — the token carries signed data, verifiable without storage.
Same word "token", very different machines.

### APIs #10–#12: token sessions

The same session machine as APIs #7/#8, with the UUID token as the
session ID. Sessions live in `token_sessions.txt` — one
`token,session_data,expiry_time` line each — but no cookie carries
anything: **you** carry the token and present it on every call.

**API #10 — `GET /token-sessions/create?data=<text>`** stores your
data under a fresh UUID token and returns the token in the response
body:

```bash
curl "http://localhost:5000/token-sessions/create?data=hello%20token"
```

**API #11 — `GET /token-sessions/data-by-url?token=<token>`** reads
your data back with the token in the URL — easy to test from a
browser address bar, and a lesson in itself: URLs get logged,
bookmarked, and shared, so real systems avoid putting tokens in
them.

**API #12 — `GET /token-sessions/data-by-header`** reads your data
back with the token in the standard header:

```bash
curl -H "Authorization: Bearer <token>" http://localhost:5000/token-sessions/data-by-header
```

Both read APIs share one lookup and answer alike: active → `200`
with your data; no token, unknown token, or expired token → `401`
with a `status` field naming the failure (`no_token`,
`unknown_token`, `expired_token`), and expired lines are purged
from the file. Compare with cookie sessions: cookies travel
automatically, tokens must be sent deliberately — that is why
browsers use cookies and APIs use tokens. And where animal IDs
needed a collision-redraw loop (10,000 possibilities), a UUID's
2¹²² possibilities make collisions a non-issue — which is why real
session IDs look like UUIDs.

## Run it

Local (Python 3.12+):

```bash
cd services/panda
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
flask --app wsgi run --port 5000
```

Docker:

```bash
docker build -t panda services/panda
docker run --rm -p 5000:5000 panda
```

Tests:

```bash
pip install pytest
python -m pytest tests -q
```

## Layout

- `app/__init__.py` — app factory (`create_app`), JSON error handlers
- `app/config.py` — all settings as plain constants; read it and you know everything
- `app/public.py` — public (unauthenticated) APIs, one blueprint
- `app/echo.py` — the `/echo` reflection API
- `app/cookies.py` — cookie APIs (`/cookies/counter`)
- `wsgi.py` — entry point for gunicorn / flask run
- `tests/` — pytest suite
- `docs/code-flow.txt` — plain-language walkthrough of the code

New APIs land one at a time, each with tests and a row in the table above.
