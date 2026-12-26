# Lesson 31 — TCP SYN Flood [Network]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**Priority 2 opens: the network block, and its first idea — exhaust the *waiting room***
Every TCP connection begins with a three-way handshake: the client sends **SYN** ("I want to talk"), the server replies **SYN-ACK** ("okay, I'm listening") and — this is the load-bearing detail — **reserves a slot in a small table of half-open connections** while it waits for the client's final **ACK** ("great, let's begin"). Only when the ACK arrives does the connection become real and the slot move to the established list. If no ACK arrives, the server holds the slot, re-sends the SYN-ACK a few times, and eventually gives up after a timeout.

The SYN flood weaponises the reservation: the attacker fires **thousands of SYNs per second, usually with spoofed source addresses** (Lesson #32's material — fake return addresses, often of machines that don't exist), and **never sends the final ACK** for any of them. Each SYN costs the attacker one small packet and zero state. Each SYN costs the server a slot in that half-open table, held for the full timeout. The table is finite — historically quite small — and once it is full of ghosts, the server **cannot accept any new connection at all**. Real users get refused or time out. The server itself is healthy: CPU fine, bandwidth often fine, application fine. It is simply a restaurant where every table has a "reserved" sign placed by prank callers who never show up — the kitchen works, the room is full of nobody.

**Why spoofing matters here (and what it really buys)**
Three things. First, **no comeback**: the server's SYN-ACKs fly off to the spoofed addresses, never to the attacker, so the attacker never even sees the replies — a pure one-way fire hose. Second, **no cleanup**: a *real* machine that receives an unexpected SYN-ACK replies RST ("I never asked for this"), which actually frees the server's slot quickly; a spoofed address belonging to no machine (or a filtered one) says nothing, so the slot sits for the entire timeout — spoofing maximises how long each ghost holds its seat. Third, **no attribution**: the packets claim to come from everywhere except where they come from. Note the asymmetry the whole attack stands on: **the handshake makes the server commit resources *before* the client has proven anything at all — even that it exists.** That ordering — commit first, verify later — is the same design sin as #27's missing freshness and #29's check-then-use gap, wearing network clothes.

**DoS vs DDoS (a distinction the next lessons keep using)**
One machine *can* SYN-flood a server (that's plain DoS), but modern servers and pipes absorb a lot; the real-world form is **DDoS** — the same flood arriving from thousands of machines at once (the botnet of #104 is the usual source). The defence problem changes with the D: you cannot block the attacker's address when there are a hundred thousand of them and most are spoofed anyway.

**The fix — SYN cookies, one of networking's elegant answers**
The classic defence doesn't enlarge the waiting room; it **abolishes** it. With **SYN cookies**, when a SYN arrives the server does *not* store anything. Instead it crafts its reply's sequence number as a **cryptographic hash of the connection details (source, destination, ports) plus a secret and a time counter** — the "cookie" — and sends the SYN-ACK, remembering nothing. Two outcomes:
- If the client was a ghost, nothing was stored, nothing is held — the attacker's flood now costs the server one packet and zero memory. The table cannot fill; there is no table.
- If a real client's ACK comes back, it carries that sequence number +1 — the server **recomputes the hash, checks it matches**, and only *then* builds the full connection state. The proof of legitimacy is carried by the client itself, in the reply — the server stored state only for connections that proved a real, reachable client completed the handshake.

Recognise the shape? It's **#9's server-side token pattern and #27's freshness, at the packet layer**: don't store state for unproven strangers; make the other side carry a verifiable token; commit resources only after the proof checks out. Around it, the supporting defences: **rate-limiting and upstream scrubbing** (absorbing/filtering floods before they reach the server — the modern cloud answer, since a big enough flood can also fill the *pipe*, which no server-side trick fixes), larger backlog queues and shorter half-open timeouts (raise the cost, don't remove the flaw), and ingress filtering against spoofing at the network edge (BCP 38 — if every network dropped packets whose source address isn't really theirs, spoofed floods lose their shield; deployment is the eternal problem).

**Detection signature:** a server whose half-open (SYN-RECEIVED) count is pinned at maximum while established connections and CPU look normal — a room full of reservations and no diners.

**Thread:** Priority 1 attacked *meaning* (what requests say); Priority 2 starts by attacking *capacity* (how much state a service holds for strangers). Denial of service is not theft and not impersonation — nothing is read, nothing is forged — the service is simply made unavailable, which for a business is damage enough.

Next is **#32 — IP Spoofing [Network]**: the fake return address this lesson kept borrowing — what it is, where it still works, and why the modern internet mostly (but not entirely) designed it out of the important rooms.

---

## Memory Map — #31 TCP SYN Flood (tiny)

```
#31 TCP SYN FLOOD — fill the waiting room with ghosts
  handshake: SYN → server reserves a slot in the half-open
  table → SYN-ACK → waits for final ACK → connection real.
  the slot is held for the whole timeout if no ACK comes.

THE ATTACK: thousands of SYNs/sec, usually SPOOFED sources,
  final ACK never sent. each SYN costs the attacker one
  packet, zero state — and costs the server a held slot.
  table full of ghosts → real users refused. server CPU,
  app, bandwidth all fine. a restaurant fully "reserved"
  by callers who never arrive.

WHY SPOOFING: SYN-ACKs go to the fake addresses (one-way
  fire hose) · no real machine answers RST to free the slot
  early, so ghosts hold longest · source is untraceable.
ROOT SIN: the server COMMITS resources before the client
  proves anything — even that it exists. (cf. #27, #29)

DoS = one source · DDoS = the flood from thousands of
  machines (botnets, #104). can't block a crowd of fakes.

THE FIX — SYN COOKIES (abolish the waiting room)
  store NOTHING on SYN. the reply's sequence number IS a
  hash of (src, dst, ports, secret, time) — a cookie.
  ghost? nothing held; the flood costs zero memory.
  real ACK returns cookie+1 → recompute hash → match →
  only THEN build connection state. the client carries
  the proof; state is committed only after it verifies.
  (= #9's token pattern + #27's freshness, at packet level)
SUPPORT: rate limits + upstream scrubbing (a flood can
  also fill the PIPE — no server trick fixes that) · bigger
  backlog, shorter timeouts (raise cost, not a cure) ·
  edge anti-spoof filtering, BCP 38 (deployment eternal)

DETECTION: SYN-RECEIVED pinned at max, established + CPU
  normal — reservations everywhere, diners nowhere.

THREAD: Priority 1 attacked MEANING. Priority 2 opens by
  attacking CAPACITY — nothing stolen, nothing forged,
  the service just isn't there. Availability is a property too.
NEIGHBOURS: #32 IP Spoofing (the fake address) · #38 UDP/
            DNS Amplification (the flood, multiplied)
```
