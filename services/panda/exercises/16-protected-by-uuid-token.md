# Exercise 16 — Protected data behind a UUID token

**API:** `GET /protected/by-uuid-token?token=<token>`
**You will learn:** the same protected data, guarded by a
token you carry yourself — and why a token only works if the
server stored it.

## What this API does

Same vault as Exercise 15 — the details in `data.txt` — but
this door opens for a **UUID token session token** (APIs
#10–#12), presented in the URL. Success says
`"protected_by": "UUID token session (token in URL)"`.
Failures are `401`:

| Status | Meaning |
|---|---|
| `no_token` | No `?token=` in the URL |
| `unknown_token` | Token not found in `token_sessions.txt` |
| `expired_token` | Token's session expired (line purged) |

## The theory

Nothing about the *data* changed — only the key. Instead of a
cookie the browser carries automatically, you carry a UUID and
present it deliberately on each call. And the check is the
same kind as the cookie guard's: a **server-side lookup**. The
UUID means nothing by itself (Exercise 9); it works here only
because `/token-sessions/create` stored a line for it.

That gives you the sharpest test of understanding in this
series: a token from `/tokens/generate` is a perfectly good
UUID — and it is worthless here, because nobody stored it.

## Real-world scenario

API keys and access tokens guarding a paid resource are this
pattern: a weather API, a maps API, a download link with a
token in it. The provider stores issued tokens, checks each
request against the store, and can revoke one token without
disturbing anyone else. The URL transport is the simple,
demo-friendly variant — Exercise 11 covered why real systems
prefer headers (URLs get logged and shared).

## The exercise

1. Call with no token:
   `curl -i http://localhost:5000/protected/by-uuid-token`
   **Checkpoint:** `401 no_token`, with `how_to_get_access`
   pointing at `/token-sessions/create`.
2. Create a token session and keep the token:
   `curl "http://localhost:5000/token-sessions/create?data=hello"`
3. Call the protected API with it:
   `curl "http://localhost:5000/protected/by-uuid-token?token=<token>"`
   **Checkpoint:** `200 authorized`, same `data` as Exercise
   15 — compare them. One vault, different key.
4. Now the key test: get a fresh token from
   `curl http://localhost:5000/tokens/generate` and try it.
   **Checkpoint:** `401 unknown_token`. Same shape, same
   randomness — but never stored, so never valid.
5. Open `token_sessions.txt`, find your token's line, and
   delete it. Call again. **Checkpoint:** `401 unknown_token`
   — you just revoked a token by hand, the server-side way.

## Three ways to do it

### curl

Best here: the token lives in the URL, visible in every
command, and steps 4–5 are quick terminal experiments.

### Browser

Works fine — paste the full URL including `?token=...` into
the address bar. Notice the token sitting in your browser
history afterwards: that visibility is the lesson of
Exercise 11, live.

### Postman

Paste the token into the Params tab (key `token`) so the URL
stays readable; Postman builds the query string for you.

## Best way: curl

The whole exercise is about *which string you present* —
curl keeps every string on screen, nothing hidden in a jar.

## Check yourself

- Exercises 15 and 16 return identical `data`. List everything
  that *did* change: transport, who carries the credential,
  what the server checks, how you revoke it.
- Why does `/tokens/generate`'s output fail here even though
  it is a valid UUID? Answer in terms of storage, not format.
- A colleague says "UUID tokens are secure because nobody can
  guess one." Step 5 showed a second, independent requirement.
  What is it?
