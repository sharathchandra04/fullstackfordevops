# Lesson 21 — Deserialization Attack (the general case)

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**Same attack, wider map**
#20 was the web-facing instance: cookies and tokens rebuilt as objects. #21 removes the "(Web)" and looks at the pattern everywhere serialized objects travel — because the browser was never the interesting boundary. The interesting boundary is **any place a more-trusted component rebuilds objects from bytes a less-trusted component could write.** That pattern lives all over real systems, and most of it never touches HTTP.

**Where it lives beyond the web**
- **Message queues and event buses** (Kafka, RabbitMQ, JMS): services publish serialized objects; consumers deserialize whatever arrives. Whoever can publish — a compromised low-value service, a misconfigured producer account — can hand every consumer a crafted object. One poisoned message, many victims, all of them *internal* and therefore trusted-network machines.
- **RPC and distributed-object systems** (Java RMI, older .NET remoting, Java's JMX): entire protocols whose job is shipping serialized objects between machines — historically the richest source of deserialization RCE incidents in enterprise Java.
- **Caches and shared stores** (Redis, memcached, distributed session stores): service A writes an object; service B — often more privileged — reads and rebuilds it. A write path into the cache from anywhere less trusted is a deserialization attack waiting for its reader.
- **Files and imports:** "load this saved workspace/project file" features in thick clients and admin tools — the file *is* a serialized object graph; opening it is deserializing it (the desktop cousin of #19's malicious uploads).
- **Mobile/desktop sync and backups:** restore-from-backup flows that rebuild object state from a supplied archive.

**What generalises from #20 — and what changes**
The mechanism is identical: attacker-chosen class + attacker-chosen state + hooks that fire on rebuild + gadget chains assembled from whatever libraries the *victim process* loads. What changes in the general case is the **blast geometry**:
- The victim is often not the internet-facing app but a **back-end worker** — closer to databases, internal APIs, and cloud credentials, running with broader privileges precisely because "only internal traffic reaches it."
- The trust assumption is stronger and therefore wronger: "this queue is internal" replaces "this cookie is ours" as the sentence that ages badly. Internal networks have compromised members too — and #8 (SSRF) and #15 (one worn-down human) are how outsiders become insiders.
- Detection is harder: no HTTP logs, no WAF — a poisoned message looks like every other message until the worker rebuilds it.

**The gadget chain, stated generally**
Worth one clean pass, because it is the concept that makes deserialization different from every earlier injection: the attacker does **not** inject code. The code — every gadget — already exists, shipped and trusted, inside the victim's own libraries. The payload is only *data arranged so that the victim's own code executes in an attacker-chosen order*: object A's hook calls a method on object B, whose hook calls into C… each step legitimate, the *composition* malicious. Defending is therefore not about spotting "bad code" in the payload — there is none — but about **never letting untrusted bytes choose the objects**. It is the mirror image of #18's object ladder: SSTI walks the object graph at *expression* time; a gadget chain walks it at *rebuild* time.

**The fix — same rules, applied at every boundary, not just the web tier**
1. **Data-only formats between components** (JSON/Protobuf-style schemas): components exchange *values in a declared schema*, and each side builds its own objects with its own code. If a queue message can't name a class, it can't smuggle one.
2. **Authenticate the producer, not just the channel:** sign/verify payloads (HMAC or signatures) so "can write to the queue" is not the same as "can feed the deserializer." Verify **before** rebuilding, always (#20's rule).
3. **Class allowlists where native deserialization is unavoidable** (Java look-ahead filters / `ObjectInputFilter` exist for exactly this): the deserializer may rebuild *these named classes only* — everything else is rejected before any hook fires. This turns "any class on the classpath" into a short, audited list.
4. **Segment trust honestly:** consumers that rebuild objects run with the least privilege their job allows, and queues/caches get per-service write permissions — so one low-value producer can't address every high-value consumer.
5. **Treat deserialization errors and exotic class names in payloads as security telemetry** everywhere, not just at the edge.

**Pair summary — #20 vs #21:** one vulnerability class, two maps. #20: the attacker is a *web user* and the blob rides cookies/tokens. #21: the attacker is *anything that can write where a trusted process reads* — a queue, a cache, a file, a peer service — and the victim is usually deeper inside. If you remember one sentence: **deserialization is code execution scheduled by whoever supplied the bytes — so bytes that choose classes must be as trusted as code deployments.**

Next is **#22 — Clickjacking**: a change of physics — no parser, no injection; the attack is played entirely with pixels, frames, and the user's own clicking finger.

---

## Memory Map — #21 Deserialization Attack, general (tiny)

```
#21 DESERIALIZATION ATTACK — #20 without the browser
  boundary that matters: a MORE-trusted process rebuilds objects
  from bytes a LESS-trusted one could write — anywhere, not just HTTP

WHERE IT HIDES (general case)
  QUEUES/BUSES (Kafka/RabbitMQ/JMS): one poisoned message → every
    consumer rebuilds it — internal, privileged, unlogged by WAFs
  RPC / distributed objects (RMI, JMX, old .NET remoting)
  CACHES (Redis/memcached): low-priv writer → high-priv reader
  FILES: "open saved project/workspace" = deserialize on open
  BACKUPS/restores and sync archives

WHAT GENERALISES: same mechanism (attacker class + state + hooks +
  gadget chain) — new GEOMETRY: victim is a back-end worker, nearer
  the DB and cloud keys, shielded by "the queue is internal"
  (the sentence that ages badly; cf. #8, #15 making insiders)

GADGET CHAIN, cleanly: the attacker injects NO code. Every gadget
  already ships inside the victim's libraries; the payload is data
  arranged so the victim's OWN code runs in attacker-chosen order.
  #18 walked the object graph at expression time; this walks it
  at REBUILD time.

FIX (every boundary, not just the web tier)
  DATA-ONLY formats + schemas (JSON/Protobuf): a message that
    can't name a class can't smuggle one
  SIGN payloads; verify the PRODUCER before rebuilding (#20 rule)
  CLASS ALLOWLIST where native is unavoidable (Java ObjectInputFilter):
    named classes only, rejected before any hook fires
  least-privilege consumers · per-service queue/cache write rights
  deserialization errors + exotic class names = security telemetry

ONE SENTENCE: bytes that choose classes must be as trusted as
  code deployments — deserialization is execution scheduled by
  whoever supplied the bytes.
NEIGHBOURS: #20 web instance · #19 malicious files · #22 Clickjacking
            (no parser at all — pixels and the user's finger)
```
