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

`Authorization: Bearer` is the closest thing the API world
has to a universal handshake:

**Every major API.** GitHub, Stripe, OpenAI, Slack, AWS
(variant signing), Google APIs — documentation for all of
them reduces to "send this header". SDKs, Postman
collections, and API gateways are built around it. When a
DevOps engineer integrates a new service, the first artifact
is usually a token and the second is this header.

**Service-to-service auth.** Microservices authenticate to
each other with bearer tokens (often JWTs, Exercise 14)
because headers need no browser machinery: any HTTP client
can set them, gateways can validate them centrally, and they
compose with TLS. The header is also where *scopes* ride
along conceptually — the token record says what its bearer
may do.

**The classic failure modes.** Proxies that strip the
`Authorization` header (Apache's CGI handling famously does),
clients that send `Bearer` with the token but the gateway
expects a different scheme, tokens with stray whitespace from
copy-paste, and header-size limits when tokens grow (JWTs
with many claims). "Works locally, 401 in production" is
very often a header that didn't survive the trip — and the
fix starts with echoing what actually arrived (Exercise 2).

**Why not cookies for APIs?** Cookies are a browser contract
with automatic sending — convenient for browsers, dangerous
for APIs (CSRF exists because browsers send cookies
automatically). Header tokens are explicit: nothing sends
them unless code does, which kills CSRF by construction and
fits non-browser clients. The two transports map to the two
client worlds, and mature systems use both deliberately.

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

## Check yourself — break it and see

1. **Compare the logs.** Make a header call, then read
   Panda's terminal log line; compare with Exercise 11's.
   *Hint:* look for your token in each.
   *Notice:* the header call's log line is clean. Same
   credential, same server — the transport decided whether
   the secret hit the disk.
2. **Mangle the scheme.** Try `bearer`, `BEARER`, `Bearer `
   (trailing space), `Bearer  <token>` (two spaces), and
   `Bearer	<token>`.
   *Hint:* predict each; the parser splits on whitespace and
   lowercases the scheme.
   *Notice:* which survive tells you how forgiving the
   parser is. Real gateways vary — "works in curl, fails in
   the SDK" often lives in this gap.
3. **Send two headers.** `curl -H "Authorization: Bearer
   <garbage>" -H "Authorization: Bearer <valid>"`.
   *Hint:* check which token the server used (valid → 200,
   garbage → 401).
   *Notice:* both orders return `401` — the two headers
   arrive combined into one comma-joined value that no
   longer parses as a single `Bearer <token>`. Duplicate-
   header handling differs across servers and proxies, and
   disagreement between layers about which value counts is
   a request-smuggling primitive. Observe, don't assume.
4. **Strip it like a proxy.** Call through a header-dropping
   simulation: send the request *without* the header but
   with everything else identical, and read the `401`
   message.
   *Hint:* the error tells you the expected format.
   *Notice:* good 401 messages teach the fix. In production,
   this exact symptom (header present at client, absent at
   server) means something in the middle removed it.
5. **Oversize the token.** Send a 10,000-character "token".
   *Hint:* watch the status — and whether the server stays
   responsive.
   *Notice:* `unknown_token`, no drama. Header size limits
   exist at proxies (often 8KB); giant JWTs colliding with
   them is a real production failure this previews.

**Think it through**

- Why does header auth eliminate CSRF while cookie auth
  invites it? *Hint:* who decides to attach the credential
  in each case?
- A gateway validates the token, then forwards the request
  *with* the header to the service. Name a risk and a
  benefit of forwarding vs stripping after validation.
- Your SDK sends `Authorization: Bearer` correctly, but
  production returns 401 while staging works. List the
  suspects in order. *Hint:* think about what differs
  between environments — proxies, secrets, clocks.
