# Exercise 13 — Log in and get a JWT

**API:** `POST /auth/login`
**You will learn:** authentication, how a JWT is built
(header.payload.signature), and why the payload is readable but
tamper-proof.

## What this API does

You POST JSON credentials; Panda checks them against
`userdatabase.txt` (three fictional users: `arjun/arjun123`,
`priya/priya123`, `rohan/rohan123`) and answers with a signed
JWT:

```bash
POST /auth/login   {"username": "arjun", "password": "arjun123"}
→ 200 {"token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhcmp1biIs...", ...}
```

Wrong password *or* unknown user → the identical `401
invalid_credentials`. The token expires in 3 minutes
(`JWT_LIFETIME_SECONDS = 180` in `app/config.py`).

## The theory

**Authentication** answers "who are you?" — here, by checking a
password. Two details in this API are production-grade habits:
the error never reveals *which* field was wrong (otherwise
attackers can enumerate valid usernames), and the password
comparison is constant-time (no timing hints).

The **JWT** (JSON Web Token) is three base64url parts joined by
dots:

- **Header** — `{"alg": "HS256", "typ": "JWT"}`: how it was
  signed.
- **Payload** — the *claims*: `sub` (subject = username), `iat`
  (issued at), `exp` (expires at). Anyone can decode and read
  this — base64 is an encoding, **not encryption**. Never put
  secrets in a payload.
- **Signature** — HMAC-SHA256 of `header.payload` using a secret
  only the server knows. Change one character of the payload and
  the signature no longer matches.

That signature is the breakthrough versus Exercises 10–12: the
token **verifies itself**. No `token_sessions.txt` lookup is
needed — any server holding the secret can check the signature
and expiry. The cost: a JWT cannot be revoked before it expires
(there is no list to delete it from), which is why lifetimes are
short — 3 minutes here, typically 5–15 in production, paired with
refresh tokens for longer sessions.

Panda builds the JWT by hand with the Python standard library
(`hmac`, `hashlib`, `base64`, `json`) — read `make_jwt()` in
`app/auth.py` and you have read the whole machine. Real projects
use a JWT library; the machine underneath is identical. One
teaching simplification to notice: passwords in
`userdatabase.txt` are plain text (the file's header warns about
it). Production stores one-way hashes (bcrypt/argon2) — a future
exercise.

## Real-world scenario

Login is the most attacked endpoint on the internet, and
this miniature contains its core defenses:

**Credential stuffing.** Attackers replay billions of
leaked username/password pairs against login endpoints.
Defenses layer up: rate limiting, breached-password
screening, MFA, and — visible here — error messages that
never reveal whether the username exists, so attackers can't
enumerate valid accounts to target. The identical `401` for
wrong-password and unknown-user is a deliberate anti-
enumeration control, not laziness.

**Password storage.** Panda compares plain text because the
file must be readable for teaching; production stores
one-way hashes (bcrypt, argon2) with per-user salts, so a
database leak doesn't hand attackers usable passwords — they
must crack each hash at great expense. The comparison here
uses `hmac.compare_digest` (constant-time) for the same
reason production compares hashes in constant time: timing
differences leak information.

**JWT issuance at scale.** In OAuth 2.0 / OpenID Connect
systems, this login step is the authorization server issuing
tokens; the JWT's claims (`sub`, `exp`, plus `iss`, `aud`,
scopes in real systems) are the contract every downstream
service verifies. Secret management becomes the DevOps
center of gravity: signing keys live in KMS/HSMs, rotate on
schedules, and are published as JWKS for verifiers. A leaked
signing secret is total compromise — anyone can mint tokens
for any user — which is why Exercise 14's tamper test fails
only while the secret stays secret.

**Lifetime economics.** Three minutes here; production
access tokens run 5–60 minutes, paired with refresh tokens
for continuity. Short lifetimes bound the damage of a leak
and the staleness of permissions, at the cost of more
refresh traffic — a tunable trade-off every auth system
makes explicitly.

## The exercise

1. Log in as `arjun` / `arjun123`. **Checkpoint:** `200` with a
   token of three dot-separated parts, `expires_in_seconds: 180`.
2. Decode the middle part (base64url). **Checkpoint:** you can
   read `{"sub": "arjun", "iat": ..., "exp": ...}` in plain
   JSON — and `exp - iat = 180`. The payload hides nothing.
3. Log in with a wrong password, then with a nonexistent user.
   **Checkpoint:** identical `401` responses, word for word. The
   API refuses to say which part failed.
4. Send a malformed body: no JSON, or missing `password`.
   **Checkpoint:** `400` — bad *request shape* is a different
   failure from bad *credentials*.
5. Save the token (Postman variable or shell variable). Exercise
   14 spends it — within 3 minutes, so move quickly, or log in
   again there.
6. Read `make_jwt()` in `app/auth.py`. **Checkpoint:** you can
   point at the exact line where the signature is computed, and
   explain what would break if the secret changed.

## Three ways to do it

### Postman

Method `POST`, URL `http://localhost:5000/auth/login`, **Body →
raw → JSON**:

```json
{"username": "arjun", "password": "arjun123"}
```

Send, then save the token: Tests tab →
`pm.environment.set("jwt", pm.response.json().token)`. To decode
the payload, paste the middle part into any base64 decoder — or
use Postman's console. The saved `{{jwt}}` flows straight into
Exercise 14.

### curl

```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"username": "arjun", "password": "arjun123"}' \
  http://localhost:5000/auth/login
# decode the payload (second part) of a token:
echo "<middle-part>" | tr '_-' '/+' | base64 -d; echo
```

### Browser

A browser address bar cannot POST a JSON body, so login is not
doable by navigation alone. (An HTML form could POST form data,
but this API expects JSON — the mismatch is itself instructive:
login APIs are built for programmatic clients and app code, not
address bars.)

## Best way: Postman

Login is a POST with a JSON body whose output (the token) feeds
the next exercise — Postman's body editor and variable saving
make that flow seamless, and its console helps with decoding.
curl is a strong second and the fastest way to decode the payload
in step 2.

## Check yourself — break it and see

1. **Enumerate the users.** Try logging in as `arjun` with a
   wrong password, then as `nobody` with any password.
   *Hint:* compare status, body, and message word for word.
   *Notice:* indistinguishable. Now imagine the API said "no
   such user" — you could harvest valid usernames for a
   stuffing attack. Error design is security design.
2. **Try injection.** Username `' OR '1'='1`, password
   anything; then username `arjun|admin`.
   *Hint:* watch the status.
   *Notice:* plain `401` — there is no query language to
   inject into; the file lookup just misses. Injection needs
   an interpreter; know which of your inputs reach one.
3. **Case and whitespace.** Try `Arjun`, `arjun ` (trailing
   space), and password `arjun123 `.
   *Hint:* predict each.
   *Notice:* all fail — comparisons are exact. Production
   systems normalize usernames (lowercase) deliberately;
   passwords never. Decide which fields get normalization
   and document it.
4. **Type confusion.** Send `{"username": 123, "password":
   true}`, then `{"username": "arjun"}` (no password), then
   a JSON array body.
   *Hint:* which get `400` vs `401`?
   *Notice:* shape errors (`400`) vs credential errors
   (`401`) are different failure classes. APIs that blur
   them confuse clients and leak validation details.
5. **Mint many tokens.** Log in five times quickly and
   collect the tokens.
   *Hint:* compare them; then use the first one in Exercise
   14 after the fifth login.
   *Notice:* all five are valid simultaneously — stateless
   issuance has no "one session" concept unless you build
   one. Revoking "all sessions" for JWTs requires extra
   machinery (denylists, version claims).
6. **Rotate the secret.** Change `JWT_SECRET` in
   `app/config.py`, restart Panda, and try an old token in
   Exercise 14.
   *Hint:* predict the status before calling.
   *Notice:* `bad_signature` — every outstanding token died
   at once. Secret rotation is both the emergency brake and
   a mass-logout event; production systems overlap keys
   (JWKS with multiple key IDs) to rotate without the cliff.
   Restore the secret when done.

**Think it through**

- The payload is world-readable. A product manager asks to
  put the user's email and role in it "to save a database
  call". Argue for and against. *Hint:* staleness, size,
  sensitivity, and who can read it.
- Why compare passwords in constant time if the error
  message is already identical? *Hint:* response *timing*
  is also a message.
- Access tokens live 3 minutes here. What breaks if they
  live 30 days, and what breaks if they live 30 seconds?
  *Hint:* leak window vs refresh load vs clock skew.
