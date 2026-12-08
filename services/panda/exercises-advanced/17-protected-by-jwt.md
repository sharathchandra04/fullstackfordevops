# Exercise 17 (Advanced) — Protected data behind a JWT

**API:** `GET /protected/by-jwt` (with `Authorization: Bearer <jwt>`)
**You will learn:** stateless verification under real pressure
— cross-instance trust, secret rotation, algorithm confusion,
and the revocation gap you cannot patch, only price in.
**Do the [basic exercise](../exercises/17-protected-by-jwt.md) first.**

## The deeper picture

Exercises 15–16 verified credentials by *looking them up*.
This guard verifies by *mathematics*: recompute the HMAC,
compare, check the clock. Three consequences dominate real
JWT operations:

- **Trust travels with the token.** Any process holding
  `JWT_SECRET` can verify — and any process holding it can
  also *mint*. The secret is simultaneously the verification
  key and the issuing key (HS256 is symmetric). One leaked
  secret = forge tokens for any user, including users that
  do not exist yet.
- **Revocation has no handle.** There is no list to edit.
  The standard mitigations are all indirect: short lifetimes
  (Panda: 3 minutes), refresh-token checks at renewal time,
  or a denylist — which quietly reintroduces the server-side
  lookup JWTs were meant to avoid.
- **The algorithm is part of the attack surface.** Verifiers
  that accept whatever `alg` the token claims have been
  breached by `alg: none` (skip the signature) and by
  RS256→HS256 confusion (verify with the *public* key as an
  HMAC secret). Panda's `verify_jwt()` pins `alg` to exactly
  `HS256` before checking anything else — find that line and
  understand why it sits where it does.

## Break it and see

1. **The transplant that works.** Log in on this Panda, then
   present the JWT to a *second* Panda instance (fresh
   folder, empty session files) with the same `JWT_SECRET`.
   **Expected:** `200 authorized`. Contrast with Exercise
   16, step 3 — no shared store exists or is needed. This is
   the microservice property: verification is local.
2. **Secret mismatch.** Change `JWT_SECRET` on the second
   instance only and repeat. **Expected:** `401
   bad_signature`. Now rotate the secret on *both* — every
   outstanding token dies at once. Describe the production
   version of this moment (deploy ordering, user impact)
   and why real systems use key IDs (`kid`) and overlapping
   keys instead.
3. **`alg: none` attack.** Hand-build a token: header
   `{"alg":"none","typ":"JWT"}`, payload with `sub: arjun`
   and a future `exp`, empty signature. **Expected:** `401
   malformed_token` — refused at the structure step, before
   signature logic. Read `verify_jwt()` and confirm the
   refusal is the `alg` pin, not the empty signature.
4. **The unrevocable window.** Log in, confirm the protected
   call works, then delete `arjun`'s line from
   `userdatabase.txt` (his "account is closed") and call
   `/protected/by-jwt` again — then `/auth/profile`.
   **Expected:** by-jwt still returns `200` (the token alone
   is trusted; this API never consults the user file), while
   profile returns `401 unknown_user` (it does). Same token,
   two answers — the difference is a design decision per
   endpoint, and you just found it. Restore the line.
5. **Clock games.** Note a fresh JWT's `exp`, then set
   `JWT_LIFETIME_SECONDS = 5`, restart, log in, and call at
   +4s and +6s. **Expected:** `200`, then `401
   expired_token`. In production the same check runs on
   every service's clock — which is why fleets sync time
   (NTP) and verifiers allow a few seconds of leeway.

## Check yourself

- Step 4 is the exercise's core finding. For a banking API,
  which endpoint's behavior do you want — by-jwt's or
  profile's? What does each choice cost per request?
- A denylist "fixes" revocation. Trace what it does to the
  statelessness property, step by step, until you can state
  precisely what was traded away.
- HS256 vs RS256 for a 20-service fleet: who holds what key
  in each design, and which breach is worse — a leaked
  verification key in HS256 or in RS256? Why?
- Panda's secret is a constant in `config.py`, visible in
  git. List everything that breaks the day this repo's
  secret is treated as real, and the deploy-time pattern
  that replaces the constant (the config comment names it).
