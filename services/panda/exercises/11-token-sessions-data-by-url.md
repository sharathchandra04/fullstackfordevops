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

Credentials in URLs are a case study in convenience vs
exposure:

**Where URL tokens are correct.** Password-reset links,
email-verification links, and magic sign-in links put a
token in a URL *deliberately*: the token is single-use,
short-lived, and bound to one action, so the leak window is
tiny and the convenience (click from email) is the point.
S3 presigned URLs are the industrial version — a signed,
expiring URL granting one operation on one object, safe to
share precisely because it self-destructs.

**Where they cause incidents.** API keys in query strings
(`?api_key=...`) were common in early APIs and still appear
in legacy integrations. They leak through every system that
records URLs: web server access logs (which are shipped to
log aggregators, retained for months, and visible to many
employees), browser history (synced across devices), analytics
tools that capture full URLs, `Referer` headers to third
parties, and screenshots in bug reports. Security scanners
flag "sensitive data in URL" as a finding for these reasons,
and log-scrubbing pipelines exist largely to clean up after
this transport.

**The DevOps view.** When you inherit a system using URL
tokens, the remediation list is mechanical: move credentials
to headers, scrub historical logs, rotate exposed tokens,
and add scanner rules so they don't return. Recognizing the
pattern in a log line — a long random string in a query
parameter — is a genuinely useful incident-response reflex,
and this exercise puts one in *your* logs so you can see it.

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

## Check yourself — break it and see

1. **Find your token in the logs.** After a successful call,
   look at the terminal where Panda is running.
   *Hint:* find the request line for
   `/token-sessions/data-by-url`.
   *Notice:* your full token is printed in the access log.
   Now make a header call (Exercise 12) and compare log
   lines. One transport writes secrets to disk by default;
   the other doesn't.
2. **Share the link.** Copy the full URL and open it in a
   different browser (or a private window).
   *Hint:* no login, no setup — just paste.
   *Notice:* it works. The URL *is* the credential; sharing
   the link shares the session. This is why "copy link"
   buttons and URL tokens must never meet.
3. **Dig through history.** Find the token in your browser
   history and, if you used curl, in `~/.bash_history`.
   *Hint:* `history | grep token`.
   *Notice:* three separate systems recorded your credential
   without asking. Each is a place an attacker (or an
   over-broad log pipeline) can harvest it.
4. **Double the parameter.** Call with
   `?token=<valid>&token=<garbage>`, then reversed.
   *Hint:* predict which token the server uses.
   *Notice:* the first one wins (`request.args.get`).
   Duplicate-parameter handling is an API contract detail
   that parameter-pollution attacks exploit when different
   layers (proxy vs app) pick different values.
5. **Expire, then replay.** Expire your token (edit the file),
   call to get `expired_token`, call again.
   *Hint:* watch the status change between the two calls.
   *Notice:* `expired_token` → `unknown_token`: the first
   call purged the line. Even failure responses mutate
   state here — a detail worth noticing in any API you audit.

**Think it through**

- Password-reset links are URL tokens. List the properties
  that make them acceptable, and check each against API
  session tokens. *Hint:* single-use, lifetime, scope,
  binding.
- Your log aggregator has 90 days of URLs containing tokens.
  What do you do, in what order? *Hint:* rotation beats
  scrubbing — why?
- S3 presigned URLs put a signature in the query string and
  are considered safe to share. What makes them different
  from this exercise's token? *Hint:* expiry + scope +
  signature over the operation itself.
