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

The protected endpoint is where stateless auth pays off —
and where its failure modes concentrate:

**Gateway and service verification.** In microservice
fleets, an API gateway or each service verifies JWTs locally
with the issuer's public key (RS256 + JWKS in production;
Panda's HS256 shared secret is the teaching version). No
per-request call to an auth service means auth scales with
the fleet and survives auth-service outages for
already-issued tokens. This is the architectural reason JWTs
won: verification is a local computation, not a network
dependency.

**Algorithm confusion — a real CVE class.** Early JWT
libraries trusted the token's own `alg` header, letting
attackers switch RS256 to HS256 (signing with the *public*
key as HMAC secret) or to `none` (no signature at all).
Panda's refusal of anything but HS256 is that lesson
encoded: the verifier, never the token, chooses the
algorithm. Security reviews of JWT code start here.

**Revocation and lifecycle gaps.** Stateless tokens can't
be un-issued. Production answers: short lifetimes plus
refresh-token rotation, denylists for emergencies (which
reintroduce state — the thing JWTs avoided), per-user token
version claims checked against a store, and `unknown_user`
checks like Panda's for deleted accounts. The tension is
fundamental: statelessness and revocability trade off, and
mature systems pick a point on the spectrum per risk tier.

**Clock skew.** `exp` checks compare the issuer's clock
with the verifier's. Fleets with drifting clocks produce
"token expired" errors for fresh tokens — production
verifiers allow small leeway (30–60s) and DevOps keeps NTP
healthy. When `expired_token` spikes after a deploy, clocks
and lifetime config are suspects one and two.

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

## Check yourself — break it and see

1. **Tamper each part separately.** Take a valid token and
   produce three forgeries: (a) payload `sub` changed to
   `priya`; (b) payload `exp` pushed a year out; (c) one
   character flipped in the signature.
   *Hint:* decode/re-encode the payload with base64url;
   keep everything else identical.
   *Notice:* all three → `bad_signature`. The signature
   covers header+payload as one string; there is no
   "small" tamper. Forgery (b) is the attack that matters
   most — eternal tokens — and it fails the same way.
2. **Swap parts between tokens.** Log in as arjun and priya;
   combine arjun's header+payload with priya's signature.
   *Hint:* predict the status.
   *Notice:* `bad_signature` — signatures bind to exact
   content, not to "a real signature from somewhere". Parts
   are not interchangeable Lego.
3. **Try `alg: none`.** Build header
   `{"alg":"none","typ":"JWT"}`, payload
   `{"sub":"arjun","exp":9999999999}`, empty signature
   (`header.payload.`).
   *Hint:* base64url-encode each part.
   *Notice:* `malformed_token`. The verifier refuses the
   algorithm outright — the CVE-class defense, live.
4. **Change the password under a live token.** Log in as
   arjun; edit `userdatabase.txt` to change arjun's
   password; call profile with the old token.
   *Hint:* predict before calling.
   *Notice:* `200` — the token knows nothing about passwords.
   Stateless tokens survive credential changes until expiry;
   "change password → log out everywhere" requires extra
   machinery (token versions, denylists). Restore the file.
5. **Delete and resurrect the user.** Log in as arjun,
   delete his line, call profile (`unknown_user`), restore
   the line, call again with the same token.
   *Hint:* the token never changed.
   *Notice:* `200` again. Identity (token) and account state
   (file) are separate checks; the endpoint requires both.
   Account deletion in production must consider live tokens
   explicitly.
6. **Race the expiry.** Log in and call profile every 30
   seconds, watching `token_expires_in_seconds`.
   *Hint:* note the exact call where it flips to `401`.
   *Notice:* the boundary is `now >= exp` — no grace period.
   Production verifiers add leeway for clock skew; Panda
   doesn't, so you can see the raw edge.

**Think it through**

- Verification checks signature before expiry. What does an
  attacker learn if expiry is checked first? *Hint:* forged
  tokens with future `exp` vs past `exp` would answer
  differently.
- Compare the three credential systems (cookie sessions,
  token sessions, JWT) on: where state lives, revocation,
  client storage, and failure modes. Which fits a mobile
  app? A banking portal? A service mesh? *Hint:* there is
  no single winner — argue from the trade-offs you
  observed.
- A deploy rotates the JWT secret with no overlap. Describe
  the user-visible incident and the production fix. *Hint:*
  key IDs (`kid`) and JWKS with two active keys.
