# Lesson 32 — IP Spoofing [Network]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**The return address is just a field — and nothing checks your handwriting**
Every IP packet carries a **source address**: "this came from X, reply to X." It feels like an identity. It is not. It is a **text field the sender fills in**, and the internet's routers — whose only job is to move packets toward their *destination* — historically never asked whether the source address on a packet belongs to the network it actually arrived from. IP spoofing is simply **writing someone else's address (or a nonexistent one) in that field**. The packet travels normally. The reply goes to the address written — which is the entire point, and also the entire limitation.

**The limitation that shapes everything: spoofing is one-way**
If you spoof, **you cannot see the replies** — they go to the real owner of the address you borrowed. So spoofing is useless for anything needing a conversation (you can't log in, browse, or hold a session as the spoofed address across the open internet; the answers never reach you). Everything spoofing is good for follows from "send without receiving":

- **Hiding inside a flood** (#31): SYN floods spoof so replies scatter, RSTs don't come back to free slots, and the true source disappears. Spoofing there isn't impersonation — it's *anonymity plus non-cooperation*.
- **Reflection** (coming in #38): send a small request to a third-party server with the *victim's* address spoofed as the source. The server's (bigger) reply goes to the victim. The third party becomes an unwitting weapon, and the victim sees traffic from a legitimate server, not from the attacker. Spoofing is what makes the mirror aimable.
- **Bypassing address-based trust**: where anything still grants access *because of* the source address — old Unix r-services (the historical textbook case), sloppy firewall rules, "internal-only" APIs that trust packets claiming internal addresses arriving on the wrong interface, allowlists keyed on IP. Wherever "it came from a trusted address" is treated as proof, a forged field becomes a forged proof. (Notice the family resemblance to #26: a claim supplied by the client, believed by the server.)
- **Local-network mischief**: on a shared LAN segment the game changes — the attacker often *can* see replies (they're on the same wire), so spoofing blends into ARP spoofing (#34) and becomes two-way impersonation of the gateway or a neighbour. Same field, different neighbourhood, much stronger attack.

**Why blind TCP spoofing mostly died (and what actually killed it)**
The classic 1990s attack — spoof a trusted host, predict the server's TCP sequence numbers, and inject into a session *blind*, without ever seeing a reply — was real (the Mitnick attack is the famous case). Two things killed it. First, **sequence numbers became properly randomised** (#28's lesson applied by operating systems: an unpredictable ISN means the blind attacker can't guess the number the server is waiting for, so their forged packets are discarded). Second, the trust model died: services stopped granting access by source address alone, because #9–#15's whole block is the story of identity moving to *proofs* — passwords, tokens, keys — that a packet header can't forge. What survives today is spoofing where **no reply is needed** (floods, reflection) or **where the attacker shares the wire** (LAN attacks) — exactly the two shapes above.

**The fix — and whose job it actually is**
1. **Ingress/egress filtering (BCP 38):** every network should drop packets *leaving* it whose source address isn't one of its own, and drop packets *arriving* that claim to be from inside when they came from outside. If universally deployed, spoofing would be nearly impossible — the packet would die at the first honest router. It is cheap, known since 2000, and still incompletely deployed, because the network that filters protects *everyone else*, not itself — a classic tragedy of the commons, which is why #31 listed it as "deployment eternal."
2. **Never trust the source address as identity:** an IP is a *routing hint*, useful for rate-limiting and logging, never for authorisation. Identity comes from credentials and cryptography (the identity block), full stop. Any rule that reads "allow if from X" should be read as "allow anyone who can write X" — sometimes that's an acceptable risk (defence-in-depth layer), never as the only lock.
3. **Unpredictable sequence numbers & modern TCP:** kept current by the OS — the reason blind session injection is a museum piece.
4. **Cryptographic identity at higher layers:** TLS, IPsec, SSH — protocols that prove *who* with keys (#46/#47 ahead) make the header's claim irrelevant even when it's forged.

**Detection note:** a single host can barely detect it is being spoofed *to* — the packets look ordinary; detection lives upstream (providers seeing floods of impossible sources) and in the effects (#31's full waiting room, #38's unexplained replies arriving for requests you never sent — which is, in fact, how reflection victims first notice: their logs fill with answers to questions they never asked).

**Thread:** #31 borrowed the fake address; #32 names it. The deep lesson is one the course keeps restating in new clothes: **any field the sender fills in is a claim, not a fact** — true of a role in a cookie (#26), a header through a proxy (#24), and an address on a packet. Systems are safe exactly where they refuse to confuse the two.

Next is **#33 — Packet Sniffing [Network]**: the passive twin — not writing false packets, but *reading true ones*, and why encryption turned the shared wire from an open book into a pile of sealed envelopes (with the metadata still written on the outside).

---

## Memory Map — #32 IP Spoofing (tiny)

```
#32 IP SPOOFING — the return address is a field, not a fact
  every packet carries a SOURCE address the sender types in.
  routers deliver by DESTINATION and historically never check
  whether the source is real. spoofing = writing someone
  else's (or a fake) address in that field.

THE LIMIT THAT SHAPES IT: replies go to the address written —
  NOT to you. spoofing is ONE-WAY. no conversations, no logins,
  no sessions as the borrowed address. good only for:

  hiding in floods (#31): replies scatter, no RST comes back,
    source untraceable — anonymity, not impersonation
  reflection (#38): request to a 3rd party "from the victim"
    → its bigger reply lands on the victim; the mirror is
    aimable only because the source field is forgeable
  beating address-based trust: "allow if from X" really means
    "allow anyone who can WRITE X" (cf. #26 client claims)
  LAN exception: same wire = attacker SEES replies → two-way
    impersonation; blends into ARP spoofing (#34)

WHY BLIND TCP SPOOFING DIED
  1990s form: spoof a trusted host + predict sequence numbers
    + inject blind (Mitnick). killed by (1) RANDOMISED sequence
    numbers (#28 applied by OSes) and (2) identity moving to
    proofs a header can't forge (passwords, tokens, keys).

FIX
  BCP 38 filtering at every edge: drop packets whose source
    isn't really from where they arrived. cheap, known since
    2000, still patchy — filtering protects OTHERS, not you:
    tragedy of the commons
  never use source IP as IDENTITY — routing hint, rate limits,
    logs: yes. authorisation: never
  unpredictable sequence numbers (OS keeps this current)
  crypto identity above IP: TLS/IPsec/SSH prove WHO with keys,
    making the forged header irrelevant

DETECTION: hard at the victim — packets look ordinary. shows
  upstream, or as effects: full waiting rooms (#31), replies
  arriving for requests you never sent (#38's first symptom).

THREAD: any field the sender fills in is a CLAIM, not a fact —
  role cookie (#26), forwarded header (#24), packet address.
  safety = refusing to confuse the two.
NEIGHBOURS: #31 (borrows it for floods) · #34 ARP Spoofing
            (the LAN, two-way version) · #38 (reflection)
```
