# Lesson 27 — Replay Attack [Cryptography]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**#25's twin, one level down: replaying messages, not credentials**
Lesson #25 replayed a *credential* — a finished proof of authentication. #27 is the same idea generalised to **any signed/authorized message or transaction**: the attacker records a legitimate message off the wire (or from a log, a proxy, a compromised endpoint) and **re-transmits it verbatim** so the receiver performs the action a second time. The message is genuine — correctly encrypted, correctly signed — and that's precisely the problem: **cryptography can prove a message is authentic without proving it is *new*.** A signature answers "who sent this and was it altered?" It is silent on "have I already acted on this exact message before?"

**The canonical shapes**
- **Transaction replay:** a recorded "transfer $500 to X" (or "open the gate," "dispense," "unlock") message is sent again → the action executes twice. The attacker needs no key and breaks no cipher; they need only a copy of one good message and a receiver that doesn't track what it has already processed.
- **Authentication handshake replay:** recorded login/challenge-response exchanges re-sent to impersonate a party — the historical disease of early challenge-response and ticket protocols before freshness was designed in (Kerberos built timestamps + authenticators specifically to kill this; #25's pass-the-ticket is what happens at its edges).
- **Cross-context replay:** a message captured in one context replayed in another where it also validates — a token/signature meant for service A presented to service B (the audience-confusion shape from #14), or a test-environment message replayed against production. Same bytes, wrong room.
- **Blockchain's version (worth knowing, it's the cleanest formalisation):** a signed transaction replayed on a *different chain* after a fork — valid signature, wrong ledger — which is why modern chains bind a chain ID into every signature: context binding, again.

**Why encryption and signatures don't stop it**
This is the conceptual heart of the lesson, and it surprises people: replay is not a failure of confidentiality or integrity — the two things crypto is famous for. The replayed message is *supposed* to be readable by the receiver and *is* bit-for-bit what the genuine sender sent. The missing property is a fourth one, less famous and entirely the protocol designer's job: **freshness** — proof that this message belongs to *this moment, this conversation, this single use*. Protocols that forget it are faithfully executing yesterday's orders today.

**The freshness toolkit — how protocols make recordings worthless**
1. **Nonce** (number used once): the receiver issues or demands a unique random value per exchange; it's *inside* the signed material, and the receiver remembers used nonces (within a window) and rejects repeats. A replayed message carries a spent nonce → rejected on sight. (#14's authorization code and #25's single-use rule are nonces wearing application clothes.)
2. **Timestamp + window:** the message carries its creation time inside the signature; the receiver accepts only messages a few minutes old, with clocks loosely synchronised. A recording ages out almost immediately. (Kerberos' authenticator works this way.)
3. **Sequence numbers:** each message in a session carries a counter, covered by the integrity check; the receiver tracks the expected next number. A replay repeats an old number → rejected; this is exactly how TLS records and IPsec anti-replay windows work — yes, the protocols carrying your traffic right now run an anti-replay counter on every packet stream.
4. **Challenge–response:** the receiver speaks first with a fresh random challenge; the valid reply must be computed *over that challenge*. A recorded reply was computed over yesterday's challenge and matches nothing today — passkeys (#25) are this idea at the identity layer.
5. **Context binding:** include *where this is valid* inside the signed material — audience, chain ID, channel/session identifier — so a message lifted into another room fails its own signature check there.

**The design rule that falls out**
Whenever you design or review a protocol/message flow, the authenticity question ("is it signed?") is only half the review. The other half: **"if an attacker records this exact message and sends it again tomorrow / twice / over there, what happens?"** If the honest answer is "it works again," the protocol has a replay hole no cipher upgrade will fix — the fix is always one of the five freshness mechanisms, added *inside* the authenticated material (a nonce outside the signature can simply be swapped; freshness must be *covered by* the proof, or it isn't part of the proof).

**#25 vs #27, kept apart:** #25 replays a *credential* to impersonate a user to a service; the fix family was expiry/rotation/binding of tokens. #27 replays *any protocol message* to duplicate an action or impersonate a party; the fix family is freshness engineered into the protocol. Same disease — a genuine artifact accepted twice — at two different floors of the building.

Next is **#28 — Weak RNG [Cryptography]**: every freshness mechanism above is made of random numbers — so what happens when the "random" numbers aren't?

---

## Memory Map — #27 Replay Attack (tiny)

```
#27 REPLAY ATTACK — re-send a genuine message; get the action twice
  record a legitimate message (wire/log/proxy) → retransmit VERBATIM.
  it is correctly encrypted, correctly signed — and still an attack.
  a signature proves AUTHENTIC; it does NOT prove NEW.

SHAPES
  transaction replay: "transfer $500" executes a second time
  handshake replay: recorded login exchange impersonates a party
  cross-context: message for service A / test env replays into
    service B / production (cf. #14 audience confusion)
  chain fork replay → fixed by binding a chain ID in the signature

WHY CRYPTO ALONE DOESN'T STOP IT
  confidentiality ✓ integrity ✓ — FRESHNESS ✗. replay breaks
  neither famous property; it exploits the missing fourth one.
  the protocol is faithfully executing yesterday's orders today.

FRESHNESS TOOLKIT (make recordings worthless)
  NONCE: unique per exchange, INSIDE the signed material,
    receiver remembers + rejects repeats (cf. #14's code, #25)
  TIMESTAMP + window: signed creation time; minutes-old only
    (Kerberos authenticators)
  SEQUENCE NUMBERS: counter under the integrity check; old
    number = reject (TLS records, IPsec anti-replay — live now)
  CHALLENGE–RESPONSE: reply computed over a FRESH challenge;
    recordings answer yesterday's (passkeys, #25)
  CONTEXT BINDING: audience / chain ID / session inside the proof

DESIGN RULE: "signed?" is half the review. Other half: "recorded
  and re-sent tomorrow / twice / over there — what happens?"
  freshness must be COVERED BY the signature, not stapled outside it.

vs #25: #25 replays a CREDENTIAL (impersonate a user) · #27 replays
  a MESSAGE (duplicate an action). Same disease, different floor.
NEIGHBOURS: #25 Credential Replay · #28 Weak RNG (freshness is
            built from random numbers — what if they're not?)
```
