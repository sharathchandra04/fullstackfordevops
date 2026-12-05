# Exercise 11 — Token in the URL

**API:** `GET /token-sessions/data-by-url?token=<token>`
**You will learn:** how credential transport affects security —
and why URLs are the worst place for a token.

## What this API does

Presents your token as a query parameter and returns your
session data:

```
GET /token-sessions/data-by-url?token=0948668f-c217-4856-8559-c74619ea604c
```

Active token → `200` with your data. Failures are all `401`
Unauthorized, with a `status` naming the cause: `no_token`,
`unknown_token`, `expired_token` (expired lines are purged from
`token_sessions.txt`). The response also reports
`token_received_via: "url"`.

## The theory

A credential must travel from client to server somehow. The URL
is the most convenient transport — it works in a browser address
bar, in a bookmark, in a copied link — and the most dangerous,
because URLs are *recorded* everywhere:

- **Server and proxy logs** store full URLs by default.
- **Browser history** keeps them on disk.
- **Referer headers** can leak the URL to third-party sites.
- **Screenshots and shared links** carry the token with them.

Anyone who obtains the URL obtains the session. That is why real
APIs reject tokens in URLs — with one famous exception:
password-reset and magic-login links, where the URL token is
single-use and short-lived by design. The `401` status is also
part of the lesson: `401 Unauthorized` is the conventional answer
to every credential failure (compare the cookie session's
400/404/410 — same machine, different conventions; APIs
standardized on 401 + a machine-readable reason).

## Real-world scenario

You have seen URL tokens in "reset your password" emails and
"sign in with this link" flows — deliberately one-shot. You have
also seen the incident reports: API keys in URLs committed to
git, tokens in URLs pasted into bug reports, session URLs in
analytics exports. A DevOps engineer scrubbing logs for secrets
is cleaning up exactly this transport choice. Knowing *why* the
header (Exercise 12) replaced the URL is the point of doing this
exercise in a browser and watching the token sit in your history.

## The exercise

1. Create a token session (Exercise 10) and call this API with
   your token in the URL. **Checkpoint:** `200`, your data,
   `token_received_via: "url"`.
2. Call it with no `token` parameter. **Checkpoint:** `401
   no_token`.
3. Call it with a made-up UUID. **Checkpoint:** `401
   unknown_token`. Note: the status code is the same 401; the
   body's `status` field carries the detail.
4. Now look at your browser history (or shell history, if you
   used curl). **Checkpoint:** the full token is sitting there in
   plain text. That is the vulnerability, demonstrated on
   yourself.
5. Expiry: edit your token's line in `token_sessions.txt` to
   move the expiry into the past, then call again.
   **Checkpoint:** `401 expired_token`, and the line is purged —
   call once more and it becomes `unknown_token`.

## Three ways to do it

### Browser

Paste the full URL (with token) into the address bar. It works
instantly — and step 4's history check is the real lesson. Also
notice: the token is visible to anyone looking at your screen.

### curl

```bash
curl "http://localhost:5000/token-sessions/data-by-url?token=$TOKEN"
curl "http://localhost:5000/token-sessions/data-by-url"   # 401 no_token
```

Your shell history (`history` command) now contains the token —
the same leak, different log.

### Postman

Put `token` in the Params tab (`{{token}}` if you saved it in
Exercise 10). Postman stores request history too — the URL,
token included, is kept in the History pane.

## Best way: Browser

Unusually, the browser is best *because* it demonstrates the
flaw: the token in the address bar, in history, in the page
title's neighborhood. Doing this exercise in the browser makes
the anti-pattern visceral. For real work, the answer is Exercise
12's header — this exercise exists so you understand why.

## Check yourself

- List three places a URL token gets recorded without anyone
  intending to leak it.
- Password-reset links use URL tokens safely. What two
  properties make that acceptable there but not for API sessions?
- Why does this API answer `401` for everything, while cookie
  sessions used 400/404/410? Which style would you pick for a
  public API, and why?
