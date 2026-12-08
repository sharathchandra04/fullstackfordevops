# Exercise 17 — Protected data behind a JWT

**API:** `GET /protected/by-jwt` (with `Authorization: Bearer <jwt>`)
**You will learn:** the third guard on the same vault — a
token that verifies *itself*, with no server-side lookup at all.

## What this API does

Same `data.txt` details again. This door opens only for a
**JWT** issued by `POST /auth/login` (Exercise 13), sent as a
Bearer token in the `Authorization` header. Success says
`"protected_by": "JWT bearer token (Authorization header)"`
and names you in `credential.authenticated_user`. Failures
are `401`:

| Status | Meaning |
|---|---|
| `no_token` | No `Authorization: Bearer` header |
| `malformed_token` | Not a well-formed HS256 JWT |
| `bad_signature` | Tampered, or signed with another secret |
| `expired_token` | The JWT's 3 minutes are up |

## The theory

Compare the three checks you have now seen, because this is
the heart of the whole Panda series:

- **Cookie session (#15):** server looks the ID up in
  `cookie_sessions.txt`.
- **UUID token (#16):** server looks the token up in
  `token_sessions.txt`.
- **JWT (#17):** server looks **nothing** up. The token
  carries its own proof — an HMAC signature only Panda could
  have made, plus an expiry inside the token itself.

Stateless verification is why JWTs scale across microservices:
any service with the secret can verify, no shared session
store. The price, which you can feel in step 4 below: there
is no line to delete. A JWT is valid until it expires, period.

## Real-world scenario

Microservice fleets verify JWTs exactly like this at every
service — the pattern behind "log in once, call twenty APIs."
The `authenticated_user` in the response is the `sub` claim:
the API knows *who* is calling without a database lookup,
which is why JWT payloads carry identity claims at all.

## The exercise

1. Call with no header:
   `curl -i http://localhost:5000/protected/by-jwt`
   **Checkpoint:** `401 no_token`.
2. Log in and call with the JWT:
   ```bash
   JWT=$(curl -s -X POST -H "Content-Type: application/json" \
     -d '{"username": "arjun", "password": "arjun123"}' \
     http://localhost:5000/auth/login | python3 -c "import json,sys; print(json.load(sys.stdin)['token'])")
   curl -H "Authorization: Bearer $JWT" http://localhost:5000/protected/by-jwt
   ```
   **Checkpoint:** `200 authorized`,
   `authenticated_user: arjun`, same `data` as Exercises 15
   and 16. Three keys, one vault — you have now opened all
   three.
3. Try a UUID token session token as the Bearer token.
   **Checkpoint:** `401 malformed_token` — a UUID is not a
   JWT, and this door checks the *kind* of credential, not
   just its presence.
4. **The revocation contrast:** with a fresh JWT, call the
   API (works). Now try to "log out" the way you did in
   Exercises 15–16 — there is no file and no line to delete.
   Wait for expiry (3 minutes) or just reflect: **Checkpoint:**
   the JWT keeps working until `exp`, no matter what. That is
   the JWT trade-off, felt rather than described.
5. Tamper: change one character in the payload part of the
   JWT and call again. **Checkpoint:** `401 bad_signature`.

## Three ways to do it

### Postman

Best for the login → save token → call chain: save the JWT
as a variable in Exercise 13's flow and reuse it here via
the Authorization tab.

### curl

Best for the tamper and cross-credential steps (3 and 5) —
every header is visible in the command.

### Browser

Cannot set the `Authorization` header from the address bar —
this door is for programmatic clients, as in Exercises 12
and 14.

## Best way: Postman

Chaining login into the protected call is Postman's home
turf; drop to curl for the tamper test.

## Check yourself

- Put the three guards in a table: what the client carries,
  what the server checks, where state lives, how access is
  revoked. (You have now *felt* every cell of that table.)
- Why can any microservice verify a JWT without calling an
  auth service — and what shared thing must every one of
  them hold?
- A leaked JWT is valid for up to 3 minutes no matter what.
  Name two design choices that limit the damage, both visible
  in Panda's config.
