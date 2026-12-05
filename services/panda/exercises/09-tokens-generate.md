# Exercise 9 — A token with nothing in it

**API:** `GET /tokens/generate`
**You will learn:** what an opaque token is, what a UUID is, and
why randomness alone is not authentication.

## What this API does

It returns a random UUID (version 4), like
`9f1c2b7e-4a5d-4e8f-b123-0a1b2c3d4e5f`. That is all. The token
names no user, grants no permission, never expires — and Panda
stores no copy of it. Call it ten times, get ten different
tokens, none of them verifiable later. The uselessness is the
lesson.

## The theory

This is an **opaque token**: a string that means nothing by
itself. A UUIDv4 is 122 bits of randomness in a standard
36-character shape (the `4` in the third group marks the version;
the format is defined by RFC 4122). With 2¹²² possibilities,
collisions are not a practical concern — contrast Exercise 7's
10,000 animal IDs.

An opaque token only becomes useful when a server *stores* it:
verification is the question "is this exact string in my list?"
Session IDs (Exercise 7) are opaque tokens that work because
`cookie_sessions.txt` remembers them. This API deliberately
skips the storage, isolating the raw ingredient — randomness,
formatted — so you can see exactly what storage adds (Exercise
10) and what signing adds instead (Exercise 13).

## Real-world scenario

UUIDs are everywhere in production systems: database primary
keys, request/trace IDs that follow a call across microservices,
idempotency keys that stop a payment being charged twice,
file names in object storage. API keys are opaque tokens with
storage behind them — the provider keeps a hashed copy and looks
yours up on each call. Knowing the difference between "random
string" and "credential" is what stops a team from shipping a
token nobody can verify or revoke.

## The exercise

1. Call the API once. **Checkpoint:** a token in UUID shape —
   8-4-4-4-12 hex digits, with a `4` starting the third group.
2. Call it five more times. **Checkpoint:** every token is
   different, and nothing else in the response changes. No user,
   no expiry, no permissions — confirm the response says so.
3. Try to *use* one: call `/token-sessions/data-by-url?token=
   <your token>` (Exercise 11's API). **Checkpoint:** `401
   unknown_token`. A token nobody stored cannot be verified —
   you just proved it.
4. Generate 20 tokens in a loop and check for duplicates.
   **Checkpoint:** none. With 2¹²² possibilities, you could
   generate billions and still expect none.

## Three ways to do it

### curl

```bash
curl http://localhost:5000/tokens/generate
for i in 1 2 3 4 5; do curl -s http://localhost:5000/tokens/generate; echo; done
```

The loop makes step 4 trivial — this is where a terminal shines.

### Browser

Open the URL and refresh: a new token each time. Fine for steps
1–2; tedious for step 4.

### Postman

Send the GET repeatedly, or use the Collection Runner to fire it
20 times. Works, but heavier than a shell loop for this job.

## Best way: curl

The exercise is about generating *many* tokens and comparing
them — a one-line loop. The browser is fine for a first look.
Postman adds nothing here; save it for chained requests.

## Check yourself

- This token cannot be verified, expired, or revoked. Which
  single addition fixes all three? (Storage — Exercise 10.)
- Why is 2¹²² possibilities safe against guessing, while
  Exercise 7's 10,000 is not? How long would each take to
  brute-force at a billion guesses per second?
- A UUID contains no information. Name two production uses where
  that emptiness is exactly what you want.
