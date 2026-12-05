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

This is how API access works across the industry: a client
obtains a token (from a login, a dashboard, an OAuth flow) and
presents it on every call. Mobile apps store tokens in the
device keychain; CI pipelines inject them as secrets; microservice
A calls microservice B with a token B can verify. When a token
leaks (committed to git, printed in a log), incident response is
revoke-and-reissue — possible precisely because the server keeps
the list, unlike JWTs (Exercise 13).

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

## Check yourself

- Exercise 7's cookie and this token are both opaque IDs with
  server storage. What actually changed? Name two consequences
  for the client.
- Your token leaks into a log file. What can an attacker do, for
  how long, and what does the server do to stop them? Compare
  with a leaked JWT (Exercise 13).
- Why does the response set no cookie? What would break if it
  did both?
