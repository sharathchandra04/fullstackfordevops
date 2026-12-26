# Lesson 25 — Credential Replay

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**The attack with no attack in it**
Credential replay is the simplest idea in the whole course: the attacker **captures a valid credential exactly as it was used, and uses it again, unchanged.** No guessing (#11), no lists of other people's passwords (#12), no cracking (#13), no forgery — the credential is genuine, so every check the server performs passes honestly. The vulnerability is not in the credential; it's in the server's willingness to accept **the same proof twice**.

**The family this belongs to: proof that doesn't expire**
Replay works wherever authentication is a *reusable artifact* rather than a *fresh event*:
- **Session cookies / tokens** (#9/#10): capture the cookie — from logs, a proxy, an insecure network, malware — and present it from the attacker's machine. The server sees its own genuine token. This is session hijacking described from the replay angle: the token is a recording of "this user authenticated," and recordings can be played back.
- **Pass-the-hash** (the enterprise classic, Windows/NTLM networks): the attacker steals the password's *hash* from a compromised machine and authenticates with the hash itself — never needing the password, never cracking anything — because the protocol accepts the hash *as* the credential. The hash becomes a replayable recording of the password.
- **Captured login requests / API keys / signed URLs:** a complete recorded request (or a long-lived bearer API key, or a Kerberos ticket in "pass-the-ticket") re-sent later, from elsewhere, still works — because nothing in it says "only once," "only from here," or "only now."
- **OTP codes inside their window:** a one-time code phished in real time and used within its validity minute is replay in miniature — the code was genuine; it was just spent by the wrong person first.

**Why it works — the missing ingredients**
A replayable credential is missing one or more of the three bindings that make a proof *fresh and personal*:
1. **Time binding** — a short expiry / timestamp, so an old recording is a dead recording.
2. **Use binding** — single-use semantics (a nonce the server remembers and burns, like #14's authorization code): the second presentation is rejected *because* it's the second.
3. **Context binding** — the proof is tied to *this* channel/device/session (TLS channel binding, DPoP/mTLS keys from #14, IP/device signals), so a recording lifted out of its context stops working.
Strip all three and authentication degenerates into: *whoever presents the magic string is the user* — and magic strings can be copied perfectly, forever, for free. That sentence is, once again, the bearer-token disease from #9/#10/#14 — replay is simply its purest symptom: not stealing the crown, but photocopying it.

**How the capture happens (the replay is trivial; the capture is the work)**
Everything from #10's theft channels applies — network sniffing where TLS is absent, logs that record tokens, XSS exfiltration, endpoint malware, phishing proxies that relay a live session (the modern phishing-kit pattern: the victim logs in *through* the attacker's proxy, MFA and all, and the attacker keeps the resulting session cookie — replay is how that heist is cashed out). Note the pattern: capture is another lesson's attack; replay is the *spending* of it.

**The fix — make proofs single-use, short-lived, and bound**
1. **Short lifetimes + rotation:** access tokens in minutes (#14), session IDs regenerated at privilege changes (#9), absolute session timeouts — shrink the window in which a recording is worth anything.
2. **Single-use where the design allows:** nonces and one-time codes that the server *burns on first use*; refresh-token rotation with reuse detection (#14) is replay defence wearing a name tag — an old token presented again proves two holders exist, so the whole family is revoked.
3. **Bind the credential to something that can't be copied:** sender-constrained tokens (DPoP/mTLS — the proof includes a key the attacker doesn't have), passkeys/FIDO2 (the signature answers a *fresh challenge*, so a recorded signature answers nothing — replay is structurally impossible, which is passkeys' deepest property), and channel binding where available.
4. **Detect the playback:** the same session appearing from two geographies/devices at once ("impossible travel," #10), a nonce arriving twice, a ticket used from a new machine — replay often *announces* itself in the telemetry if anyone is looking.
5. **Protect the capture surface:** TLS everywhere, tokens never in URLs/logs (#10), HttpOnly — starve the attacker of recordings to replay.

**Where it sits in the course:** #25 is less a new attack than the *reason half the earlier fixes exist*. Short expiry, rotation, nonces, sender-constraining, challenge-response — a large share of modern authentication design is, on inspection, anti-replay engineering. When you see a freshness mechanism in any protocol from here on, ask "what recording does this make worthless?" and you'll have found its purpose.

Next is **#26 — Privilege Escalation (Vertical & Horizontal)**: from replaying an identity to *outgrowing* one — getting rights the account was never granted.

---

## Memory Map — #25 Credential Replay (tiny)

```
#25 CREDENTIAL REPLAY — play the genuine proof a second time
  no guessing (#11), no lists (#12), no cracking (#13), no forgery:
  capture a VALID credential as used → present it again, unchanged.
  the credential passes honestly; the flaw is the server accepting
  the SAME proof twice.

WHERE IT PLAYS
  session cookies/tokens replayed from another machine (#9/#10)
  PASS-THE-HASH: the stolen hash IS the credential (NTLM) —
    no password, no cracking needed
  recorded requests · long-lived API keys · Kerberos pass-the-ticket
  OTP spent by the phisher inside its validity minute

WHY IT WORKS — three bindings missing from the proof
  TIME .... no/short expiry → old recordings stay alive
  USE ..... nothing is single-use; second presentation accepted
  CONTEXT . proof not tied to this channel/device/key → it
            works from anywhere, by anyone holding the string
  = the BEARER disease (#9/#10/#14) at its purest: a photocopied crown

CAPTURE is the work (replay itself is trivial): sniffing, logs,
  XSS, malware, phishing PROXIES that relay a live login (MFA and
  all) and keep the session cookie — replay is how it's cashed out

FIX — freshness engineering
  short lifetimes + rotation (minutes, not months)
  SINGLE-USE: nonces/codes burned on first use; refresh-token
    rotation + reuse detection = replay alarm (#14)
  BIND to the uncopyable: DPoP/mTLS keys · passkeys/FIDO2 —
    signature answers a FRESH challenge, so a recording answers
    nothing (replay structurally impossible)
  DETECT the playback: impossible travel, nonce twice, new device
  starve capture: TLS, no tokens in URLs/logs, HttpOnly (#10)

THREAD: half the fixes in #9–#15 are anti-replay in disguise.
  See a freshness mechanism → ask "what recording does this
  make worthless?"
NEIGHBOURS: #10 theft (supplies the recording) · #27 Replay Attack
            (the protocol-level twin) · #26 Privilege Escalation
```

---

### Follow-up — "isn't it just stealing the password and using it?" (user's question, 2026-12-26)

Same family, one distinction that is the whole lesson: **password theft steals the ingredient; replay steals the finished dish.**
- **Stolen password:** the attacker logs in *fresh* at the front door — faces MFA (#15) like anyone else — and the theft dies the moment the password is changed.
- **Replayed credential:** the attacker steals an artifact produced *after* authentication succeeded — the session cookie, the hash (pass-the-hash: password never known, #13 skipped), a recorded request. Presenting it skips authentication entirely: no password prompt, no MFA push, nothing on the victim's phone. And the kill switch differs: changing the password often does **not** kill an already-established replayed session — only expiry or explicit server-side revocation (#9/#14) does.
One line: password theft starts a *new* authentication; replay clones a *finished* one — which is why nothing stands between the replayed proof and the account.
