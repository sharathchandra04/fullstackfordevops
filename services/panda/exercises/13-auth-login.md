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

Login-then-token is the front door of nearly every modern
system: web apps, mobile backends, microservice fleets where
service B must verify "this request really is user X" without
calling service A every time. Stateless verification is why JWTs
scale: any instance, in any region, can verify with just the
secret (or a public key). The DevOps concerns are the secret's
lifecycle (rotation, distribution), clock skew on `exp`, and the
revocation gap — all visible in miniature here.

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

## Check yourself

- The payload is readable by anyone. Why is the token still
  trustworthy? What exactly does the signature prove?
- Why are the wrong-password and unknown-user errors identical?
  What attack does that prevent?
- A JWT cannot be revoked before expiry. Name one production
  technique that works around this, and its cost.
- Where does the 3-minute lifetime live in the token? What
  happens to already-issued tokens if you change
  `JWT_LIFETIME_SECONDS` in `config.py` and restart?
