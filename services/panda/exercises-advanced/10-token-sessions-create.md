# Exercise 10 — Create a token session

**API:** `GET /token-sessions/create?data=<text>`
**You will learn:** bearer-token issuance — the session machine
from Exercise 7, but with the credential in your hands instead
of a cookie.

## What this API does

Same storage pattern as cookie sessions, two changes: the
session ID is a UUID token (Exercise 9's ingredient, now stored),
and the token comes back in the **response body** — no cookie is
set. Sessions live in `token_sessions.txt`:

```
0948668f-c217-4856-8559-c74619ea604c,hello token,2026-12-04T23:36:09+00:00
```

Keeping the token safe is now *your* job. Lose it and the session
is unreachable; leak it and anyone can use it until it expires
(10 minutes). Whoever bears the token, bears the session — hence
the name **bearer token**.

## The theory

Cookies are a browser mechanism: the browser stores and sends
them automatically. But most API clients are not browsers —
mobile apps, CLI tools, other microservices. They have no cookie
jar, so the credential travels explicitly: the client stores the
token and attaches it to each request itself (Exercises 11–12
show the two transports).

The security model shifts with the transport. A cookie's
protections (`HttpOnly`, automatic sending only to its domain)
don't apply; instead, token hygiene is the client's
responsibility: store it securely, send it only over HTTPS,
never log it. The server's side barely changes — store, look up,
expire — which is why this API mirrors Exercise 7 line for line.
Recognizing "same machine, different transport" is the insight.

## Real-world scenario

Token issuance is the front door of the API economy:

**API access tokens.** When a developer creates an API key in
a dashboard, or a mobile app logs in and receives a token,
this exercise is happening: the server mints an unguessable
string, stores its record (user, scopes, expiry), and hands
it over. Every subsequent call is verified against that
record (Exercises 11–12). OAuth 2.0's "opaque access tokens"
are exactly this, standardized.

**Revocation as a feature.** Because the server keeps the
list, tokens can be killed instantly: user clicks "revoke",
admin disables a leaked key, a password change invalidates
all sessions. Incident response for a leaked token is
"delete the row" — measured in seconds. This revocability is
the main reason opaque tokens persist alongside JWTs, and
why high-risk APIs (payments, admin) prefer them.

**Token hygiene in the wild.** Tokens live in mobile
keychains, CI secret stores, and `.env` files — and leak
through git commits, logs, and screenshots. GitHub's secret
scanning exists because tokens in repos are an epidemic.
DevOps practice around tokens — short lifetimes, scoped
permissions, rotation, never logging them — is all downstream
of the bearer property you feel here: possession is
authorization.

**Storage at scale.** `token_sessions.txt` becomes a database
table or Redis keyspace with the same columns: token (hashed
at rest in serious systems, so a database leak doesn't leak
usable tokens), owner, scopes, expiry. The lookup must be
fast — it happens on every request — which is why token
verification is a caching and indexing concern in production
design reviews.

## The exercise

1. Call `/token-sessions/create?data=hello%20token`.
   **Checkpoint:** the response contains a UUID `token`, and —
   check the headers — **no** `Set-Cookie`. The token is yours
   to carry now.
2. Open `token_sessions.txt`. **Checkpoint:** one line: token,
   data, expiry ~10 minutes out. Storage is what makes this
   token real (contrast Exercise 9).
3. Save the token somewhere (a Postman variable, a shell
   variable, a note). You need it for Exercises 11 and 12.
   **Checkpoint:** you can retrieve it without re-creating the
   session.
4. Create a second session. **Checkpoint:** a different token, a
   second line in the file. Both sessions coexist; each token
   reaches only its own data.
5. Call without `data`. **Checkpoint:** `400`, same input rules
   as cookie sessions.

## Three ways to do it

### Postman

Send the GET with `data` in the Params tab. Then save the token:
in the response, or better, set a collection/environment variable
`token` from the response (Tests tab:
`pm.environment.set("token", pm.response.json().token)`). Every
later exercise reuses `{{token}}` — no copy-pasting, no stale
tokens. This chaining is Postman's home turf.

### curl

```bash
curl -i "http://localhost:5000/token-sessions/create?data=hello%20token"
TOKEN=<paste the token from the response>
echo $TOKEN
```

Works well; the copy-paste into `$TOKEN` is the friction Postman
removes.

### Browser

Visit the URL and read the token from the JSON. You must copy it
by hand for Exercises 11–12, and it sits in your browser history
— acceptable for a demo, a habit to avoid with real tokens.

## Best way: Postman

Token work is chained work: create → save → present → present
again. Postman variables make the token flow through Exercises
10–12 without copy-paste errors (the #1 cause of "my token
doesn't work" confusion). curl with a shell variable is a close
second and better for scripting.

## Check yourself — break it and see

1. **Revoke your own token.** Create a session, verify it
   works (Exercise 12), then delete its line from
   `token_sessions.txt` and call again.
   *Hint:* watch the status change.
   *Notice:* `401 unknown_token` — instant revocation. You
   just performed the incident-response move for a leaked
   token. Compare with Exercise 14, where this is impossible.
2. **Lose the token.** Create a session and deliberately
   don't save the token. Try to recover the session.
   *Hint:* is there any API that lists sessions?
   *Notice:* there isn't — the session is orphaned until
   expiry. Bearer tokens have no "forgot my token" flow;
   losing one means re-issuing. (The file knows, but only
   because you can read the server's disk — an attacker with
   the token doesn't need to.)
3. **Edit the token in the file.** Change one character of
   your token in `token_sessions.txt`, then present the
   original.
   *Hint:* predict the status first.
   *Notice:* `unknown_token`. Verification is exact string
   membership — one character off is a different credential.
   This is also why production stores *hashes* of tokens: the
   file itself becomes a credential list.
4. **Two sessions, one data.** Create two sessions with
   identical data.
   *Hint:* compare tokens and file lines.
   *Notice:* distinct tokens, independent lifetimes. Tokens
   identify sessions, not content — deduplication is not a
   thing here.
5. **Flood the file.** Create 50 sessions in a loop and watch
   `token_sessions.txt` grow; time a data call before and
   after.
   *Hint:* `wc -l token_sessions.txt`.
   *Notice:* lookup reads the whole file every call — fine at
   50 lines, a design smell at 5 million. You have found the
   scaling limit that databases and indexes exist to fix.

**Think it through**

- A token leaks into a public git repo. Walk through the
  response for opaque tokens vs JWTs: who can revoke what,
  how fast, and what remains exposed? *Hint:* Exercise 14's
  token can't be deleted from any list.
- Why store a *hash* of the token server-side instead of the
  token itself? What attack does that blunt, and what does
  it cost? *Hint:* compare with password storage.
- Tokens here expire in 10 minutes. Real API keys often
  never expire. Argue both sides for a payments API.
