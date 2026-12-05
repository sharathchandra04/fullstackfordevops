# Exercise 12 — Token in the header

**API:** `GET /token-sessions/data-by-header`
**You will learn:** the `Authorization: Bearer` convention — how
the modern API world presents tokens.

## What this API does

Same lookup as Exercise 11, but the token travels in a header:

```
Authorization: Bearer 0948668f-c217-4856-8559-c74619ea604c
```

Active → `200` with your data and `token_received_via:
"header"`. Missing or malformed header → `401 no_token` (with a
message showing the expected format). Unknown/expired →
`401 unknown_token` / `expired_token`, expired lines purged.

## The theory

The `Authorization` header is HTTP's standard place for
credentials. Its value is a *scheme* plus the credential:
`Bearer <token>` means "whoever bears this token is authorized"
— no further proof of identity is asked, which is why token
hygiene matters so much. (Other schemes exist: `Basic` for
username:password, `Digest`, AWS's `AWS4-HMAC-SHA256`.)

Headers beat URLs for credentials because headers are not part of
the address: they don't land in browser history, bookmarks, or
typical access logs (servers log the request line, not headers —
though a careless debug log can still capture them). Headers also
keep the URL clean and cacheable, and every HTTP client library
supports setting them. The trade-off versus cookies: nothing is
automatic — the client must attach the header on every request,
which is precisely the control API clients want.

## Real-world scenario

Open any API documentation — GitHub, Stripe, OpenAI, AWS — and
the authentication section says some version of "send
`Authorization: Bearer <token>`". Mobile apps, CLI tools, CI
pipelines, and microservice-to-microservice calls all use it.
When a DevOps engineer wires a new service into an existing API,
this header is the integration point; when calls fail with 401,
the first checks are "is the header present, is the scheme word
right, is the token current" — exactly this exercise's failure
modes.

## The exercise

1. Call the API with your token in the `Authorization: Bearer`
   header. **Checkpoint:** `200`, your data,
   `token_received_via: "header"`. Compare with Exercise 11:
   same data, same lookup — only the transport changed.
2. Call with no `Authorization` header. **Checkpoint:** `401
   no_token`, and the message shows the expected format.
3. Call with malformed headers: just the token (no `Bearer`),
   `Bearer` with nothing after it, `Token <token>`.
   **Checkpoint:** all `401 no_token`. The scheme word is part of
   the format.
4. Call with lowercase `bearer <token>`. **Checkpoint:** it
   works — scheme names are case-insensitive.
5. Call with a wrong token. **Checkpoint:** `401
   unknown_token` — same as Exercise 11. Transport changed,
   verification didn't.

## Three ways to do it

### Postman

Use the **Authorization** tab: type `Bearer Token`, paste
`{{token}}`. Postman builds the header for you and keeps the
token out of the URL. Chaining from Exercise 10's saved variable
makes this a two-click exercise. (Or set the header manually in
the Headers tab to see the raw form.)

### curl

```bash
curl -H "Authorization: Bearer $TOKEN" http://localhost:5000/token-sessions/data-by-header
curl http://localhost:5000/token-sessions/data-by-header   # 401 no_token
curl -H "Authorization: $TOKEN" http://localhost:5000/token-sessions/data-by-header  # malformed
```

### Browser

The address bar cannot set headers — this API is unreachable
from a plain browser navigation, and that fact is itself the
lesson: header auth is for programmatic clients. (DevTools can
replay a request with edited headers via "Copy as fetch", but
that is curl in disguise.)

## Best way: Postman

Postman's Authorization tab exists for exactly this: it manages
the scheme + token format, reuses your saved `{{token}}` from
Exercise 10, and keeps the credential out of the URL and history.
curl is the best second — one `-H` flag, and the malformed-header
experiments (step 3) are quickest there.

## Check yourself

- Why do headers leak less than URLs? Name one way a header
  token can still end up in a log.
- "Bearer" means possession is authorization. What must a client
  do to deserve that trust (storage, transport, lifetime)?
- Exercise 11 and 12 share one lookup function. What does that
  tell you about where transport ends and verification begins in
  API design?
