# Exercise 8 — Read your session back

**API:** `GET /sessions/data`
**You will learn:** the full session lifecycle — lookup, expiry
enforcement, and what each failure mode means.

## What this API does

It reads your `session_id` cookie, looks the ID up in
`cookie_sessions.txt`, and answers according to what it finds:

| Situation | Status | What happens |
|---|---|---|
| Session active | `200` | Your data + seconds remaining |
| No cookie sent | `400` | `no_cookie` — nothing to look up |
| ID not in the file | `404` | `not_found`, and the server deletes your cookie |
| Session expired | `410` | `expired`, cookie deleted, line purged from the file |

## The theory

This is the other half of the session pattern: **lookup and
enforcement**. The status codes are chosen to tell the story:
`400` (you sent a bad request — no cookie), `404` (that session
does not exist), `410 Gone` (it existed but is permanently
finished — the precise code for expired resources).

Two enforcement details matter. First, **expiry is checked on the
server**, from the stored expiry field — unlike Exercise 4, where
the browser deleted the cookie and the server never knew. A
client that keeps an expired cookie and replays it gains nothing
here. Second, on `404`/`410` the server also deletes your cookie
(`Max-Age=0`, Exercise 6's trick): the client is told to forget
an ID the server will never accept again, so it stops presenting
a dead credential on every request.

## Real-world scenario

Reading a session back is where session systems earn or lose
their keep — and where their failure modes become diagnosable:

**The timeout experience.** Every "your session has expired"
page, every banking auto-logout, every "please sign in again"
mid-checkout is this API returning its `410`. The user
experience of expiry — warned or sudden, data preserved or
lost — is a product decision implemented at exactly this
lookup point.

**A debugging taxonomy.** The three failures map to three
production causes, and distinguishing them is daily DevOps
work. `no_cookie` (400): the client isn't sending the cookie —
wrong domain/path, `SameSite` blocking, cookies disabled, or a
proxy stripping headers. `not_found` (404): the server lost
the session — store flushed or evicted (Redis memory pressure
evicts keys!), wrong server without a shared store, or a
deploy that wiped local session files. `expired` (410): the
system working as designed. An on-call engineer who can split
"users getting logged out" into these three buckets has
already done most of the diagnosis.

**Hijacking and sharing.** The session ID is a bearer
credential: whoever presents it *is* the session. Cookie theft
(XSS, network sniffing without HTTPS, logs) equals account
takeover until expiry — which is why session cookies carry
`HttpOnly`, `Secure`, and `SameSite` in production, and why
sensitive actions re-check passwords. The check-yourself
section has you share a cookie between two clients to feel
this.

**Revocation.** Because the server holds the record, logout
and admin-forced sign-out are instant: delete the line. This
is the capability JWTs (Exercise 14) famously lack, and the
reason high-security systems still prefer server-side sessions
despite their storage cost.

## The exercise

1. Create a session (Exercise 7), then call `/sessions/data`.
   **Checkpoint:** `200` with your data and
   `expires_in_seconds` counting down from 600.
2. Call it again a minute later. **Checkpoint:** same data,
   smaller `expires_in_seconds` — the deadline does not slide
   (compare Exercise 4).
3. Delete the `session_id` cookie in DevTools and call again.
   **Checkpoint:** `400 no_cookie`. The session still exists in
   the file — you just can't prove it's yours. (Re-create a
   session to continue.)
4. Edit the cookie to a fake ID like `zebra99` and call.
   **Checkpoint:** `404 not_found`, and the response deletes your
   cookie — check DevTools: `session_id` is gone.
5. The expiry test: create a session, then edit its line in
   `cookie_sessions.txt` to move the expiry into the past (or
   wait 10 minutes). Call `/sessions/data`.
   **Checkpoint:** `410 expired`, your cookie is deleted, and the
   line is gone from the file. The server enforced expiry itself.

## Three ways to do it

### Browser

With DevTools open: visit `/sessions/data` to read (step 1),
delete the cookie in Application → Cookies (step 3), edit its
value to `zebra99` (step 4), and watch the server delete it in
response. The Network tab shows each status code.

### curl

```bash
curl -b jar.txt http://localhost:5000/sessions/data          # 200
curl http://localhost:5000/sessions/data                     # 400, no cookie sent
curl -H "Cookie: session_id=zebra99" http://localhost:5000/sessions/data  # 404
```

For step 5, edit the expiry in `cookie_sessions.txt` with a text
editor, then call with `-b jar.txt`.

### Postman

Send `/sessions/data` (the jar supplies the cookie), then use
the cookie jar editor to delete or change `session_id` for steps
3–4. The status code is prominent in the response pane.

## Best way: Browser

The exercise is about the cookie's lifecycle — present, deleted
by you, faked by you, deleted by the server — and DevTools shows
each transition as it happens. curl is best for the raw status
codes (`-i` shows `410 Gone` in full); run step 5 in curl once to
see it.

## Check yourself — break it and see

1. **Share your session.** Copy your `session_id` cookie value
   into a second client (another jar: `curl -H "Cookie:
   session_id=<value>"`, or a second browser profile).
   *Hint:* read `/sessions/data` from both.
   *Notice:* both succeed — the server cannot distinguish you
   from your copy. Possession is identity. This is session
   hijacking with the serial numbers filed off.
2. **Replay after expiry.** Let a session expire (or edit its
   expiry into the past), call `/sessions/data` to get `410`,
   then manually re-send the same cookie value with curl.
   *Hint:* the server deleted your cookie in the 410 response,
   but curl can ignore that and present the value again.
   *Notice:* now `404` — the line was purged, so the ID is
   unknown. Server-side expiry is final in a way Exercise 4's
   browser expiry was not.
3. **Make a session immortal.** Edit your line's expiry to
   year 2999, then read it back.
   *Hint:* check `expires_in_seconds`.
   *Notice:* an astronomical lifetime. The server trusts its
   store absolutely — store integrity *is* session security
   (compare Exercise 7, experiment 4).
4. **Delete the whole store.** Move `cookie_sessions.txt`
   aside and call `/sessions/data`.
   *Hint:* then restore it and call again.
   *Notice:* `404` while the file is gone; your session returns
   when the file does. In production this is "Redis flushed" —
   every user logged out at once, and the fix is persistence
   and replication, not code.
5. **Probe the parser.** Send cookie values: empty
   (`session_id=`), with spaces, 500 characters long, and a
   valid ID with one character changed.
   *Hint:* record the status for each.
   *Notice:* the empty value counts as *no cookie* (`400`),
   while a well-formed-but-wrong ID is `404`. The boundary
   between "absent" and "unknown" is a contract detail —
   pin it down in any API you design, because clients will
   depend on it.

**Think it through**

- Support reports: "users are logged out randomly, mostly
  after deploys." Which of the three statuses do you expect in
  logs, and what deploy property causes it? *Hint:* think
  about where sessions live relative to the deploy.
- Why does the `410` response also delete the cookie? What
  would happen over thousands of requests if it didn't?
  *Hint:* dead credentials presented forever.
- A session cookie is stolen. Compare the blast radius and
  the remediation for cookie sessions vs JWTs (Exercise 14).
  *Hint:* revocation is the difference.
