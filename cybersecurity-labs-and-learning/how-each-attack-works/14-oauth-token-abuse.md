# Lesson 14 — OAuth Token Abuse

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**Why OAuth exists — the problem it solved**
Before OAuth, letting an app act for you meant giving it your actual password ("enter your Gmail password so we can import your contacts") — total access, unrevocable except by changing the password everywhere. OAuth replaces that with **delegation by token**:

```
You ──login + consent──► Provider (Google / Microsoft / GitHub)
                              │  "This app may read your mail. Allow?"
App ◄──── tokens ────────────┘
App ──presents token──► API: "Google says I act for this user, for mail only"
```
You never give the app your password. The provider issues **tokens** — scoped, expiring, revocable permission slips. That's the design. **Token abuse is what happens when those permission slips are stolen, over-broad, or never checked** — because to the API, the token *is* the permission. Sound familiar? It's the session-ID lesson (#9/#10) wearing a bigger coat: a bearer token proves nothing about who presents it.

**The token family — know each member's danger**
- **Authorization code** — a one-time, short-lived ticket the app exchanges (with its secret, and PKCE) for tokens. Intercepted + exchangeable = account access.
- **Access token** — the working key: sent to APIs, usually **bearer** (whoever holds it, uses it), deliberately short-lived (minutes to an hour).
- **Refresh token** — the crown jewel: long-lived, exchanged silently for new access tokens. Steal this and you don't get an hour — you get *persistence*, renewing access until someone revokes it.
- **ID token (OIDC)** — a signed JWT saying who logged in. Abuse here is different: an app that doesn't verify its signature/issuer/audience may accept a token minted for a *different* app or provider.

**The abuse patterns**

**1. Theft and replay.** Tokens leak from the same stops as session tokens (#10): XSS reading tokens kept in `localStorage`, malware on the device, tokens pasted into URLs and harvested from logs/Referer, insecure app storage. The attacker replays the token from their own machine — the API can't tell. Refresh-token theft is the nightmare version: quiet, renewable, long-lived.

**2. Consent phishing — no theft needed, the user hands it over.** The attacker registers *their own* app ("Productivity Suite Pro"), sends the victim a real provider consent link, and asks for fat scopes — read mail, send mail, offline access (which is what issues the refresh token). The victim sees a genuine Google/Microsoft screen, clicks Allow… and has just granted the attacker's app durable access to their mailbox. No password stolen, no MFA defeated — MFA never even appears, because this isn't a login attack; it's an *authorisation* attack. This one has breached real organisations through Microsoft 365.

**3. Redirect and code interception.** OAuth returns the code/token through a redirect to the app's `redirect_uri`. If the provider allows loose matching (wildcards, open parameters) or the app skips the `state` check, an attacker steers that redirect to themselves and collects codes meant for the real app — the CSRF lesson (#4) reappearing inside the login flow itself.

**4. Validation failures on the receiving side.** An API that checks "is there a token?" but not **issuer, audience, expiry, or scope** accepts tokens minted for other apps, expired tokens, and tokens whose scope never included this API. The token is genuine — it's just not *for you*.

**5. Over-broad scopes that never shrink.** Apps ask for everything "just in case," users click through, and a token stolen two years later still carries mail + files + admin rights. Least privilege failed at the consent screen, long before the theft.

**The fix — layers, mapped to the patterns**
- **PKCE** (a per-flow secret the real app proves at exchange) — kills code interception; now required for public clients like mobile/SPA apps, recommended for all.
- **Exact redirect URI matching** — no wildcards, no open redirect parameters; plus `state` (and OIDC `nonce`) verified on return.
- **Short-lived access tokens + refresh token ROTATION with reuse detection** — every refresh issues a new refresh token and invalidates the old; if an *old* one is ever presented again, two parties hold it → revoke the whole family. This turns refresh-token theft from silent persistence into a tripwire.
- **Sender-constrained tokens** (DPoP / mutual-TLS) — the token only works with the holder's key, ending pure bearer replay. (Notice: this is the passkey idea arriving inside OAuth — possession of a *key*, not just a string.)
- **Store tokens like session tokens** — never in URLs, never in `localStorage` where any XSS can read them; server-side storage or protected cookies, scrubbed from logs.
- **Validate fully on every API call** — signature, `iss`, `aud`, `exp`, scope. "Has a token" is not a check.
- **Least-privilege scopes + consent governance** — apps request the minimum; organisations restrict which apps users may consent to at all (admin-consent workflows), which is the direct counter to consent phishing.
- **Revocation that works** — a real "disconnect app" that kills the refresh token, and provider-side session/token revocation on password change or incident.

**The one-line summary:** OAuth moved trust from passwords to tokens — so tokens inherited every password problem (theft, replay, over-breadth) *plus* a new one: a user can be phished into granting them legitimately. Defend the token's whole life — issuance, scope, storage, validation, rotation, revocation — or you've rebuilt the session cookie with more moving parts.

Next is **#15 — MFA Fatigue / Push Bombing**: the attack on the safety net itself — no stolen secret at all, just wearing the human down until they tap Approve.

---

## Memory Map — #14 OAuth Token Abuse (tiny)

```
#14 OAUTH TOKEN ABUSE — delegation by TOKEN instead of password
  flow: user consents at PROVIDER (Google/Microsoft) → app gets tokens →
        API trusts the token as scoped, expiring, revocable permission
  core weakness: tokens are BEARER — holder = authorised (same as #9/#10)

THE FAMILY
  auth CODE .... one-time ticket, exchanged for tokens
  ACCESS token . working key, short-lived (minutes–1 hr)
  REFRESH token  CROWN JEWEL — long-lived, silently mints new access
                 tokens → theft = PERSISTENCE
  ID token ..... signed JWT of who logged in (OIDC)

ABUSE
  THEFT+REPLAY .... XSS/localStorage, malware, URLs→logs/Referer (#10 stops)
  CONSENT PHISHING  attacker's own app + fat scopes + offline_access;
                    victim clicks Allow on the REAL provider screen →
                    durable access, no password stolen, MFA never appears
  REDIRECT/CODE ... loose redirect_uri, missing state → codes steered away
  NO VALIDATION ... API checks "has token", not iss/aud/exp/scope
  FAT SCOPES ...... everything granted, nothing ever shrinks

FIX
  PKCE · exact redirect URIs · state/nonce checked
  rotation + REUSE DETECTION on refresh tokens (old token replayed
    → two holders → revoke the family)
  sender-constrained tokens (DPoP/mTLS) — key, not just a string
  store like session tokens: never URL, never localStorage, scrub logs
  validate signature+iss+aud+exp+scope on EVERY call
  least-privilege scopes · admin-consent governance · working revocation

NEIGHBOURS: #10 token theft (the stops repeat) · #13 ends at passkeys ·
            #15 attacks MFA itself
```

### Follow-up — the Authorization Code + PKCE flow, artifact by artifact (user's own map, 2026-12-25)

The user brought this map himself — the full OAuth 2.0 Authorization Code + PKCE flow as used by a To-Do List app accessing Google Drive, organised by what is stored, where it travels, and which check fires at each gate.

**The artifacts**
- `state` — claim ticket (stops login CSRF / session swapping). Lives in the server session or an HttpOnly, Secure, SameSite=Lax cookie. Travels in the URL both ways (forward redirect and callback).
- `code_verifier` — the secret proof key (proves who started the flow). Lives in the server session / hidden memory, never in a browser URL. Leaves only in the back-channel POST.
- `code_challenge` — the hashed padlock: `base64url(SHA-256(code_verifier))`. Ephemeral request state; travels in the forward redirect to Google.
- `code_challenge_method` — the algorithm lock (`S256`; prevents downgrade/ambiguity). Forward redirect.
- `code` — one-time voucher, useless without PKCE + client auth. Lives in Google's short-lived store; returns in the callback URL.
- `client_secret` — app identity secret (confidential backend only). Backend env/vault; back-channel POST only.
- `access_token` — short-lived Drive pass (bearer). Memory / backend API client; sent as `Authorization: Bearer` to Drive.
- `refresh_token` — long-lived silent-renewal credential. Encrypted server-side DB/vault; only ever sent to Google's token endpoint.

**Flow and gates**
1. **Mint** (app → app state): generate random `state` + random `code_verifier`; compute the challenge; bind all three in the user's session with a short TTL.
2. **Forward redirect** (browser → Google): `client_id`, `redirect_uri`, `scope` (drive.file), `state`, `code_challenge`, `code_challenge_method=S256`. No `client_secret`, no `code_verifier`.
3. **Consent & voucher** (Google): user approves; Google attaches the challenge + `redirect_uri` to a single-use `code`.
4. **Callback gate** (Google → app): **Gate 1 (state)** — returned state must equal saved state (constant-time check), then consume/delete it. Mismatch = abort *before* any token exchange. (This is also where state validation runs against login-CSRF: even with TLS, an attacker can obtain a code for *their* account and inject it into a victim's callback link — TLS protects the wire, not crafted links — so the state check at the callback is what binds the callback to the browser session that started the flow.)
5. **Back-channel exchange** (app backend → Google): direct HTTPS POST with `code`, `redirect_uri`, `code_verifier`, `client_id` (+ `client_secret`). **Gate 2 (PKCE)** — Google checks SHA-256(`code_verifier`) == `code_challenge` and burns the code.
6. **Drive calls & refresh**: `Authorization: Bearer <access_token>`; on expiry, rotate via `refresh_token`; on `invalid_grant`, clear tokens and restart from step 1.

**Why two steps (authorization, then token issuance):** the front channel (browser redirects) is exposed — URLs are logged, leaked via Referer, visible to extensions — so nothing valuable may travel on it. The one-time `code` is safe to expose precisely because it is worthless without the back-channel proof (PKCE verifier + client authentication) that never touches the browser. Splitting the flow keeps every real secret on the server-to-server channel.

**Recall hooks**
- `state` = front door: "Did this browser ask for this callback?"
- PKCE = back room: "Is the caller trading the code the same client that locked it?"
- TLS = wire, not endpoint: protects transit, not crafted links, extensions, XSS, or leaked URLs — so keep secrets off the front channel.
- "PK" in PKCE = **Proof Key** (PKCE = Proof Key for Code Exchange).

---

## Deep dive — Authorization Code + PKCE: the five questions (user's questions, 2026-12-25)

### Q1. How does the flow let a To-Do List app access Google Drive — with the exact payloads?

One correction that matters: the **token exchange is form-encoded, not JSON**. JSON appears in the token *response* and in the Drive API calls. Mixing that up is the #1 beginner bug in this flow.

**Step A — Authorization request (browser redirect to Google, all query parameters):**
```
GET https://accounts.google.com/o/oauth2/v2/auth
  ?client_id=1234-abc.apps.googleusercontent.com
  &redirect_uri=https://todo.example.com/oauth/callback
  &response_type=code
  &scope=https://www.googleapis.com/auth/drive.file
  &state=9f2c…random…
  &code_challenge=E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM
  &code_challenge_method=S256
  &access_type=offline
```
(`drive.file` = the app may only touch files it created/opened — least privilege from Lesson 14's scope rule. `access_type=offline` is what earns a refresh token.)

**Step B — Callback (Google redirects the browser back, code in the query):**
```
GET https://todo.example.com/oauth/callback
  ?code=4/0AfJohXn…one-time…
  &state=9f2c…random…            ← must equal the saved state (Gate 1)
  &scope=https://www.googleapis.com/auth/drive.file
```
The handler checks state FIRST, consumes it, and only then proceeds. No tokens exist yet — the code alone is a voucher, not a key.

**Step C — Token exchange (back channel, server → Google, form-encoded POST):**
```
POST https://oauth2.googleapis.com/token
Content-Type: application/x-www-form-urlencoded

code=4/0AfJohXn…
&client_id=1234-abc.apps.googleusercontent.com
&client_secret=<backend only>
&redirect_uri=https://todo.example.com/oauth/callback
&grant_type=authorization_code
&code_verifier=dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk   ← Gate 2
```
Google verifies SHA-256(code_verifier) == the stored code_challenge, checks the redirect_uri matches, and **burns the code**.

**Token response (JSON):**
```json
{
  "access_token": "ya29.a0AfH6SM…",
  "expires_in": 3599,
  "token_type": "Bearer",
  "scope": "https://www.googleapis.com/auth/drive.file",
  "refresh_token": "1//0g…(first consent / offline access only)"
}
```

**Step D — Drive API calls (JSON, token in the header, never the URL):**
```
GET https://www.googleapis.com/drive/v3/files?fields=files(id,name,mimeType)
Authorization: Bearer ya29.a0AfH6SM…
```
Create a file (metadata JSON + content, multipart):
```
POST https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart
Authorization: Bearer ya29…
Content-Type: multipart/related; boundary=todo

--todo
Content-Type: application/json; charset=UTF-8

{"name": "todo-backup.json", "mimeType": "application/json"}
--todo
Content-Type: application/json

{"tasks": ["…"]}
--todo--
```
**Refresh (back channel, when the access token expires):**
```
POST https://oauth2.googleapis.com/token
grant_type=refresh_token&refresh_token=1//0g…&client_id=…&client_secret=…
→ { "access_token": "ya29.new…", "expires_in": 3599, … }
```

### Q2. What does "PK" mean in PKCE, and why state + code_challenge + code_challenge_method up front?

**PK = Proof Key** (PKCE = Proof Key for Code Exchange). Each of the three values sent in the first redirect answers a different attack, and all three must be sent *then* because that first request is the only moment Google can bind them to the flow:

- `state` — binds the coming callback to **this browser's session**. Without it, anyone can feed your app a callback it never asked for (login CSRF, Q4).
- `code_challenge` — a **commitment**: the SHA-256 hash of a secret the app keeps back. Sending the hash up front locks the flow to whoever holds the original verifier — like sealing a bid: you can't swap the secret later, and the hash itself reveals nothing usable.
- `code_challenge_method=S256` — names the algorithm **explicitly** so an attacker can't downgrade the flow to `plain` (challenge = verifier in clear text, readable by anything that sees the redirect). The lock and its type are declared before the code exists.

### Q3. Why two steps — authorization, then token issuance — instead of tokens directly?

Because the two steps travel on channels with opposite trust levels:
- The **front channel** (browser redirects) is *exposed*: URLs sit in history, logs, Referer headers, extensions. Anything valuable sent there must be assumed leaked.
- The **back channel** (server → Google direct HTTPS POST) is *private*: `client_secret` and `code_verifier` can travel there safely.

So the design splits the job: the front channel carries only a **one-time code that is worthless by itself**, and the real tokens are minted only after the back channel proves (PKCE + client authentication) that the caller redeeming the code is the same client that started the flow. Handing tokens out directly against `client_id`/`client_secret` in one step would force either the secret or the tokens through the browser — the two things the split exists to prevent. The redirects carry `state` forward and back as the thread tying both halves to one session: minted with the request, echoed by Google on the callback, validated (and consumed) before the exchange begins.

### Q4. TLS protects transit — so how does an attacker still get a code and attempt login-CSRF?

TLS encrypts the *wire*; it does nothing about a party who is legitimately *on* the wire. The attacker runs the flow **as themselves**:
1. They start the To-Do app's login with their own Google account, get to Google's callback step, and **stop the redirect** (browser dev tools, a proxy, simply not following it). They now hold a genuine, unused `code` bound to *their* Google/Drive account — obtained over perfectly valid TLS.
2. They send the victim a crafted link: `https://todo.example.com/oauth/callback?code=<attacker's code>&state=…` — e.g. disguised as "your to-do backup is ready."
3. The victim, already logged into the To-Do app, clicks it. If the app exchanges the code without checking state, it binds **the attacker's Drive account to the victim's app session** (login CSRF / session swapping): the victim's tasks now back up into the attacker's Drive — or, in the mirrored variant, the victim is silently logged in *as* the attacker and types their private data into the attacker's account.

Codes also leak without any attacker login: via Referer headers from the callback page, server/proxy logs that record full URLs, and open-redirect flaws — which is why codes are single-use and short-lived, and why no secret ever rides the front channel.
**Where state validation runs:** server-side, in the callback handler, as the *first* act — before the token exchange, before any token is bound to the session. The attacker's injected callback carries either no state or a state that doesn't match the victim session's saved value → abort. A check done after exchange is a check done too late.

### Q5. How do all seven artifacts fit together across the boundaries?

| Artifact | Stored | Front channel (URL) | Back channel (POST) | Job |
|---|---|---|---|---|
| `state` | server session / protected cookie | yes — out and back | no | binds callback → session (Gate 1) |
| `code_verifier` | server session only | **never** | yes, at exchange | the secret half of the proof key |
| `code_challenge` | ephemeral, with the flow at Google | yes — out only | no | the public half: hash commitment |
| `code_challenge_method` | ephemeral | yes — out only | no | pins S256, blocks downgrade |
| `code` | Google, single-use, minutes | yes — back only | yes, at exchange | the voucher being redeemed |
| `client_secret` | backend vault/env | **never** | yes, at exchange | authenticates the app itself |
| `access_token` | backend memory/client | **never** | to Drive API header | the working Drive pass (~1 hr) |
| `refresh_token` | encrypted server DB/vault | **never** | token endpoint only | silent renewal (Lesson 14's crown jewel) |

The pattern across the whole table: **the front channel only ever carries commitments and vouchers (challenge, code, state) — things that are safe to leak. Everything that is itself valuable (verifier, secret, tokens) stays on the back channel or in server storage.** Each gate fires exactly where a boundary is crossed: state at the browser→server boundary (callback), PKCE at the server→Google boundary (exchange).

---

## Memory Map — #14 OAuth Token Abuse (UPDATED, incl. PKCE deep dive)

```
#14 OAUTH — delegation by TOKEN; abuse = stolen / fat / unchecked tokens
  BEARER rule: holder = authorised (same disease as #9/#10 sessions)
  REFRESH token = crown jewel → theft = persistence
  CONSENT PHISHING: attacker's app + fat scopes + offline_access,
    victim approves on the REAL screen — no password, no MFA involved
  VALIDATE on every call: signature · iss · aud · exp · scope
  STORE tokens like session tokens: never URL, never localStorage

THE PROTECTED FLOW — Authorization Code + PKCE (To-Do app → Drive)
  PK = PROOF KEY · challenge = base64url(SHA-256(verifier))
  FRONT channel (browser, URLs — assume leaked):
      out:  client_id, redirect_uri, scope=drive.file,
            state, code_challenge, code_challenge_method=S256
      back: code + state        (voucher + claim ticket ONLY)
  BACK channel (server→Google POST, form-encoded — NOT JSON):
      code, redirect_uri, code_verifier, client_id, client_secret
      → JSON: access_token (~1 hr), refresh_token (first consent)
  DRIVE call: Authorization: Bearer <access_token> — header, never URL

  GATE 1 · callback: state returned == state saved (constant-time,
           consume it) → else ABORT before exchange  [kills login CSRF]
  GATE 2 · exchange: SHA-256(code_verifier) == code_challenge,
           code BURNED (single-use)                   [kills code theft]

  WHY TWO STEPS: front channel leaks → carry only what's worthless
    alone (code); tokens mint only after back-channel proof.
  LOGIN CSRF even WITH TLS: attacker harvests a code from THEIR OWN
    flow (TLS = wire, not endpoint), injects it into victim's callback
    → attacker's Drive bound to victim's session. State is the cure,
    checked FIRST, server-side, at the callback.
  state = "did this browser ask for this callback?"
  PKCE  = "is the redeemer the client that locked it?"

FIX STACK: PKCE · exact redirect_uri · state/nonce · rotation +
  reuse detection · DPoP/mTLS (key, not string) · least-privilege
  scopes · admin-consent governance · revocation that works
NEIGHBOURS: #10 theft stops repeat · #15 attacks MFA itself
```
