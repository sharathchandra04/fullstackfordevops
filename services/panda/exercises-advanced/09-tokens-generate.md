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

Unguessable random identifiers are quiet infrastructure
everywhere:

**Primary keys and object IDs.** UUIDs key database rows,
files in object storage, and orders in payment systems —
chosen because any service can mint one without coordinating
with a central counter, and because sequential IDs leak
business volume (order #1001 today, #1050 tomorrow tells
competitors your sales rate) and invite enumeration attacks
(`/orders/1002` — is that mine?).

**Trace and request IDs.** Distributed tracing (OpenTelemetry)
stamps every request with a random trace ID that follows it
across microservices, so one user action can be reassembled
from twenty services' logs. Idempotency keys are the same
idea for writes: a client-generated UUID lets a payment API
recognize "this retry is the same charge" and refuse to
double-bill. Both are opaque tokens whose power comes from
being stored and compared — exactly what this API omits.

**API keys.** Provider API keys (Stripe's `sk_...`, GitHub
tokens) are opaque tokens *with* storage: the provider keeps
a hashed copy, looks yours up per call, and can revoke it
instantly. The gap between this exercise's token and an API
key is precisely the storage and lifecycle around it.

**The DevOps angle.** Randomness quality is a security
dependency: tokens must come from a cryptographic RNG
(Python's `uuid4` uses the OS CSPRNG). Predictable "random"
IDs — timestamps, counters, weak PRNGs — have caused real
session-prediction breaches. When you review a system that
mints IDs, "what generates these, and can I predict the next
one?" is a first-order question.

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

## Check yourself — break it and see

1. **Hunt for a collision.** Generate 1,000 tokens and check
   for duplicates.
   *Hint:* `for i in $(seq 1000); do curl -s
   http://localhost:5000/tokens/generate; done | grep -o
   '"token":"[^"]*"' | sort | uniq -d` (Panda's JSON is
   compact — no space after the colon).
   *Notice:* no output — no duplicates. Now do the math: with
   2¹²² possibilities, how many tokens before a collision is
   *likely*? (Birthday bound: ~2⁶¹ — billions of years of
   generation.)
2. **Use the token everywhere.** Present a generated token as
   a `session_id` cookie to `/sessions/data`, and as `?token=`
   to `/token-sessions/data-by-url`.
   *Hint:* record both statuses.
   *Notice:* `404` and `401 unknown_token` — two systems, same
   verdict: unstored randomness proves nothing. Storage is
   the difference between a string and a credential.
3. **Inspect the anatomy.** Generate a token and split it on
   `-`.
   *Hint:* find the `4` at the start of the third group and
   the `8`/`9`/`a`/`b` starting the fourth.
   *Notice:* those fixed bits mark version 4 (random) and the
   variant — the rest is entropy. Format bits are why UUIDs
   are 122 random bits, not 128.
4. **Try to predict one.** Generate five tokens and stare at
   them for a pattern; then read how `uuid.uuid4()` works
   (OS cryptographic randomness).
   *Hint:* compare with Exercise 7's animal IDs, which you
   *did* brute-force.
   *Notice:* predictability, not length, is the property that
   matters. A long counter is still guessable.
5. **Forge the format.** Hand-write a UUID-shaped string
   (`11111111-2222-4333-8444-555555555555`) and present it to
   the token-session APIs.
   *Hint:* does any check care that you invented it?
   *Notice:* `unknown_token` — format validity is irrelevant;
   only presence in the store counts. Servers verify
   membership, not shape.

**Think it through**

- Sequential order IDs leak sales volume and allow
  enumeration. UUIDs fix both but make URLs ugly and indexes
  larger. When is each the right choice? *Hint:* public-facing
  vs internal identifiers.
- An idempotency key and a session token are both stored
  UUIDs. How do their lifecycles differ (who generates, when
  they expire, what a duplicate means)?
- Why must token generation use a cryptographic RNG rather
  than `random.random()`? What attack does a predictable
  sequence enable, concretely?
