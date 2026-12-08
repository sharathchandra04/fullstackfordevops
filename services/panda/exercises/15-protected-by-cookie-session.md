# Exercise 15 — Protected data behind a cookie session

**API:** `GET /protected/by-cookie-session`
**You will learn:** what a protected API actually is — the same
data, released only when a valid credential arrives — using the
cookie session from Exercises 7–8 as the key.

## What this API does

Panda has a hardcoded file, `data.txt`, with details in it
(`vault_name`, `launch_code`, `treasure_location`, …). This API
returns those details **only** if your request carries a valid
`session_id` cookie — one the server issued at
`/sessions/create` and still holds in `cookie_sessions.txt`.

Every answer names the guard: success includes
`"protected_by": "cookie session (session_id cookie)"`, and
every failure is a `401` whose `status` names the problem:

| Status | Meaning |
|---|---|
| `no_cookie` | No `session_id` cookie arrived at all |
| `unknown_session` | Cookie arrived, but no such session on the server |
| `expired_session` | Session existed but its expiry passed (line purged) |

## The theory

Until now, the APIs *created* credentials or read back the data
stored inside a session. This is the pattern those credentials
exist for: **a resource that checks a credential before it
answers.** The check here is a server-side lookup — the cookie
carries only the ID, the server's file is the authority, and the
server can revoke access at any moment by deleting one line.

Notice what the protected payload is *not*: it is not your
session data. Your session (`?data=hello`) is just the key. The
data behind the lock (`data.txt`) belongs to the server and is
the same for everyone who gets in — like a members-only page
that shows the same notice board to every member.

## Real-world scenario

Every "you must be logged in to see this page" on the web is
this API: account pages, order history, internal dashboards.
The browser carries the session cookie automatically, the server
looks the session up, and either the page renders or you are
bounced to login — the 401 here is that bounce, in JSON.

## The exercise

1. Call the API with no session at all:
   `curl -i http://localhost:5000/protected/by-cookie-session`
   **Checkpoint:** `401`, `status: no_cookie`, and a
   `how_to_get_access` field telling you to create a session.
   Note there is **no `data` field** — the vault stays shut.
2. Create a session, saving cookies to a jar:
   `curl -c jar.txt "http://localhost:5000/sessions/create?data=hello"`
   **Checkpoint:** you get a `session_id` like `cat42`.
3. Call the protected API with the jar:
   `curl -b jar.txt http://localhost:5000/protected/by-cookie-session`
   **Checkpoint:** `200`, `status: authorized`, and the `data`
   object shows the contents of `data.txt`. Open `data.txt`
   and compare — the API returned exactly those details.
4. Edit `data.txt` (change `launch_code`) and call again —
   no restart. **Checkpoint:** the new value comes back. The
   file is read fresh on every request.
5. Send a made-up cookie instead:
   `curl -b "session_id=ghost1" http://localhost:5000/protected/by-cookie-session`
   **Checkpoint:** `401 unknown_session`. A cookie is just a
   string you control — the server believing it requires the
   matching line in *its* file.

## Three ways to do it

### Browser

The most natural tool for this one: visit
`/sessions/create?data=hello` once, then visit
`/protected/by-cookie-session` — the browser sends the cookie
for you, exactly like staying logged in while you browse.
DevTools → Application → Cookies shows the `session_id` the
whole time.

### curl

Use a jar (`-c` to save, `-b` to send), as in the steps above.
`curl -i` on the failure shows the raw `401` status line.

### Postman

Postman keeps a cookie jar too: call `/sessions/create` first
and it stores the cookie; the protected call then works. Check
the Cookies tab to see what it stored.

## Best way: Browser

This guard exists *because* browsers carry cookies
automatically — doing it in the browser is doing it the way
real users experience it. Use curl afterwards to see the raw
401s.

## Check yourself

- The response to a failed call has no `data` field. Why is
  "return the data anyway, plus a warning" a dangerous pattern?
- Your session data was `hello`, but the API returned
  `data.txt`'s contents instead. In one sentence: what is the
  session *for* here?
- Delete your session's line from `cookie_sessions.txt` while
  your browser still holds the cookie, then reload. What
  status do you get, and what does it prove about who is in
  charge — the cookie or the server?
