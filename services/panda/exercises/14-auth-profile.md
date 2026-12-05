# Exercise 14 — The protected profile

**API:** `GET /auth/profile`
**You will learn:** JWT verification — structure, signature,
expiry — and how a protected endpoint decides who gets in.

## What this API does

Present your JWT as `Authorization: Bearer <jwt>` (Exercise 12's
transport, Exercise 13's token). Panda verifies it and returns
your profile from `userdatabase.txt` — `first_name`,
`last_name`, `address`, `city`, `hobbies` — never the username
or password. Every failure is a `401` whose `status` names the
cause:

| Status | Meaning |
|---|---|
| `no_token` | Header missing or malformed |
| `malformed_token` | Not a well-formed HS256 JWT (incl. `alg: none`) |
| `bad_signature` | Tampered, or signed with the wrong secret |
| `expired_token` | Signature fine, but `exp` has passed |
| `unknown_user` | Token valid, but the user no longer exists |

## The theory

Verification runs in a deliberate order — **structure →
signature → expiry** — implemented in `verify_jwt()` in
`app/auth.py`:

1. **Structure:** three parts, header parses, `alg` is exactly
   `HS256`. Refusing other algorithms (especially `none`, the
   classic algorithm-confusion attack where a token claims "no
   signature needed") is a security requirement, not pedantry.
2. **Signature:** recompute the HMAC over `header.payload` and
   compare in constant time. A forged token fails here and
   learns nothing — not even whether it *would* have been
   expired.
3. **Expiry:** only now check `exp` against the server clock.

Then the `sub` claim names the user, and the profile is read
from the database file. Notice the division of labor: the JWT
proves *identity*; the database supplies *data*. The token
carries no profile fields, so a changed address takes effect
immediately — but a deleted user produces `unknown_user`, a
valid token pointing at nobody. Real systems hit this too
(deactivated accounts with live tokens), which is why short
lifetimes and account checks both exist.

This is also where the JWT trade-off from Exercise 13 becomes
concrete: verification needed **no session storage** — no file
lookup for the token itself. Any Panda instance with the secret
could verify it. That statelessness is why JWTs dominate
microservice auth, and the revocation gap is the price.

## Real-world scenario

Every "GET /me" endpoint behind a login is this API. In a
microservice fleet, the gateway or each service verifies the JWT
locally — no round-trip to an auth service per request, which is
what makes the pattern scale. The failure taxonomy is the
debugging map: `bad_signature` spikes mean a secret mismatch
after a deploy or an attack in progress; `expired_token` spikes
mean clock skew or a lifetime misconfiguration; `unknown_user`
means account lifecycle and token lifecycle disagree. A DevOps
engineer triaging auth incidents reads exactly these signals.

## The exercise

1. Log in (Exercise 13) and immediately call `/auth/profile`
   with the JWT. **Checkpoint:** `200` with Arjun's profile —
   and confirm `username`/`password` are absent from the
   response.
2. Call without the header. **Checkpoint:** `401 no_token`.
3. **The tamper test:** decode the payload, change `sub` from
   `arjun` to `priya`, re-encode, keep the original signature,
   and call. **Checkpoint:** `401 bad_signature`. You tried to
   become Priya; the signature said no. This is the whole point
   of signing — feel it.
4. Wait 3 minutes (or log in, then edit nothing — just let the
   clock run) and call with the same token. **Checkpoint:** `401
   expired_token`. Log in again for a fresh token.
5. Send a garbage token (`Bearer hello`) and an `alg: none`
   token (header `{"alg":"none","typ":"JWT"}`, any payload, empty
   signature). **Checkpoint:** both `401 malformed_token` — the
   server refuses to even consider unsigned tokens.
6. Delete `arjun`'s line from `userdatabase.txt`, log in as
   `priya` to get a valid token... then restore the file and
   instead: log in as `arjun`, delete his line, call profile.
   **Checkpoint:** `401 unknown_user` — a genuine token for a
   user who no longer exists. Restore the line when done.

## Three ways to do it

### Postman

Authorization tab → Bearer Token → `{{jwt}}` (saved in Exercise
13). For the tamper test, decode the payload (base64), edit
`sub`, re-encode, and paste the forged token into the
Authorization tab. The response `status` field tells you which
check caught you.

### curl

```bash
curl -H "Authorization: Bearer $JWT" http://localhost:5000/auth/profile
# tamper: rebuild the payload with a different sub, keep the signature
```

curl makes the tamper test scriptable — decode, edit, re-encode,
call, all in the terminal.

### Browser

Cannot set the `Authorization` header by navigation — same
limitation as Exercise 12. Header-carried credentials belong to
programmatic clients.

## Best way: Postman

The exercise chains login → profile → tamper → profile, and
Postman's saved `{{jwt}}` plus its Authorization tab keep that
loop tight. curl is the best tool for the tamper test itself
(step 3) if you want it scripted and repeatable.

## Check yourself

- Verification checks signature *before* expiry. What would an
  attacker learn if the order were reversed?
- The profile data comes from the file, not the token. What
  breaks if the token carried the profile instead? (Think:
  stale data, payload size, sensitive fields.)
- Your tampered token got `bad_signature`, not `unknown_user`.
  Trace `verify_jwt()` and explain why the tamper is caught
  before the user lookup.
- Compare all three credential systems you have now used —
  cookie sessions (7–8), token sessions (10–12), JWT (13–14).
  For each: where does state live, how is it revoked, and what
  does the client carry? Which would you choose for a mobile
  app, and why?
