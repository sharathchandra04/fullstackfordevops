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

Every "your session has expired, please log in again" page is
this API. The distinctions matter in production debugging: `400`
means the client isn't sending the cookie (cookie settings,
domain mismatch), `404` means the server lost the session (store
flushed, wrong server in a load-balanced fleet without shared
sessions), `410` means normal timeout. A DevOps engineer reading
logs maps symptoms to these three causes constantly.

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

## Check yourself

- Step 3 deleted your cookie but the session line remained.
  Could anyone use that session now? What would they need?
- Why `410` for expired but `404` for unknown? What different
  story does each tell a debugging engineer?
- In Exercise 4 the browser enforced expiry; here the server
  does. Which is trustworthy against a malicious client, and why?
