# Lesson 38 — UDP/DNS Amplification [Network]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

> Note: at the user's direction (2026-12-31), this lesson was first discussed in simple plain English only; the detailed technical version below was added the same day, at his request.

---

## The lesson in simple plain English

**What it is, in one line:** the attacker sends a tiny question with the victim's address written on it, and a big honest server mails the huge answer to the victim. Do this millions of times, and the victim drowns in answers to questions he never asked.

**The three simple ideas inside it:**

**1. The fake return address (from #32).** DNS questions travel by UDP — think of them as postcards, not phone calls. A postcard has a "from" address written on it, and *nobody checks if that address is true*. So the attacker writes the **victim's** address in the "from" box. Every answer goes to the victim, not to the attacker.

**2. The small question with the giant answer (this is the "amplification" part).** Some DNS questions are tiny but their answers are huge. The attacker asks the smallest possible question, like: *"Tell me EVERYTHING you know about this name"* — a question of maybe 60 letters. The honest server answers with a letter of 3,000 letters or more. One small envelope in, one huge parcel out — about **50 times bigger**. The attacker spends 1 unit of his internet; the victim receives 50.

**3. Many servers, all answering at once (this is the "reflection" part).** The attacker does not use one server. He sends his fake-address postcards to *thousands* of open DNS servers all over the world, all at the same time. Every one of them faithfully mails its huge parcel to the victim. The victim's internet pipe fills up completely with these parcels. Real visitors cannot get in. The site is down — even though the attacker himself has only a small connection. He borrowed the strength of thousands of servers.

**A small story to hold it together:** Imagine you write thousands of postcards to thousands of shops: "Send me your biggest catalogue — my address is [the victim's house]." Your cost: a few postcards. The victim's cost: his house is buried under catalogues, and the real postman cannot even reach his door. That is this attack. The shops did nothing wrong — they just answered the address written on the card.

**Why does UDP allow this?** Because UDP never shakes hands. With TCP (#31), the server first checks "are you really there?" before sending anything big — a fake address cannot answer, so the trick fails. UDP just trusts the written address and sends. No checking, no questions.

**Why it is hard to fight:** the flood arriving at the victim comes from *real, honest servers* all over the world — not from the attacker. Blocking them one by one is useless, and the attacker himself is invisible: his name is nowhere on the parcels.

**How it is stopped:**
1. **Stop writing fake addresses in the first place:** internet providers should check that packets leaving their network carry real addresses of their own customers (this rule has a name — BCP 38). If every provider did this, no fake postcard could ever be sent.
2. **Close the open shops:** DNS servers that answer questions from *anyone in the world* are the ones being used as catalogue-senders. Servers should answer only their own customers, or answer big questions more slowly (rate limiting).
3. **At the victim's side:** a bigger pipe and special cleaning services that throw away the flood before it reaches the site — this treats the flood, not the cause.

**One line to remember:** amplification is making other people's servers shout at your victim — you only whisper the question, with his address on it.

Next is **#39 — BGP Hijacking [Network]**: if DNS attacks lie about *where a name lives*, BGP attacks lie about *which roads lead there* — the internet's own map gets redrawn.

---

## The detailed technical version (user asked for it, 2026-12-31)

**The mechanism, precisely**
Three ingredients, each from an earlier lesson, combine into the attack:

1. **Connectionless UDP + spoofable source (#32).** DNS queries normally ride UDP: no handshake, no state, no verification that the source IP in the packet is real. The attacker crafts query packets with the **source address forged to the victim's IP**. Every response is therefore routed to the victim. TCP would kill this — the SYN-ACK would go to the victim, the attacker could never complete the handshake, and a TCP DNS response of any size requires that completed handshake first.
2. **Asymmetric response size — the amplification factor.** The attacker chooses query types whose responses dwarf the request. The classic is `ANY` (return every record for a name), aimed at a zone with large record sets; **DNSSEC makes it worse**, because signed zones return RRSIG/DNSKEY material that inflates responses further, and **EDNS0** lets the requester advertise a large UDP buffer size so the big answer is not truncated back to TCP. Typical numbers: a ~60-byte query yields a 3,000–4,000+ byte response — an amplification factor around **50x** (some record/query combinations historically reached higher). The attacker's upstream bandwidth is multiplied by that factor at the victim.
3. **Open recursive resolvers — the reflectors.** Millions of resolvers worldwide will answer queries from *anyone* (misconfigured or deliberately open). The attacker (usually via a botnet, #104, to multiply the query rate) sends spoofed queries to thousands of them simultaneously. Each reflector believes it is answering the victim, and does so honestly. The victim receives an aggregate flood from thousands of legitimate servers — this is a **reflected, amplified DDoS**: reflected (the traffic's sources are third parties), amplified (response ≫ request), distributed (no single source to block).

**The arithmetic of an attack.** Suppose a botnet can emit 1 Gbps of spoofed queries at 50x amplification, spread across enough reflectors that none is individually saturated: the victim faces ~50 Gbps of unsolicited DNS responses. Real attacks have scaled far beyond this — the 2013 Spamhaus attack, then the largest publicised DDoS, peaked around **300 Gbps**, largely via DNS reflection. Note what the victim experiences: not queries, but *responses* — packets from real resolvers, indistinguishable in form from legitimate DNS answers, arriving at line rate and consuming the victim's link long before any server CPU is involved. This is a **bandwidth (volumetric) exhaustion** attack: the pipe dies first, exactly as in #31 the table died first — the target is always the finite resource in front of the service.

**Why each cheap defence fails alone:**
- *Block the sources?* Thousands of them, all legitimate servers that the victim's own users may need answers from; blocking DNS wholesale breaks the victim's own resolution.
- *Block the content?* Responses vary by reflector and queried name; no single signature.
- *Trace the attacker?* His address appears nowhere — that was the point of the spoofing (#32). Attribution requires cooperation from networks along the spoofed packets' *egress* path, which is why the fix below lives there.

**The fix, layer by layer:**
1. **Kill the spoofing — BCP 38 / BCP 84 (ingress/egress source-address validation).** Every network should filter packets leaving it whose source addresses are not its own. If universally deployed, a forged-source packet could never leave the attacker's network and reflection attacks of *every* kind (DNS, NTP, memcached…) would die at birth. Deployment remains incomplete because the benefit is to everyone else — a classic commons problem.
2. **Shrink the reflector pool.** Open resolvers should serve only their own customers (access control by source), and authoritative servers deploy **Response Rate Limiting (RRL)** — capping how many identical responses go to one target per second, with truncation that forces real clients onto TCP (where spoofing fails). `ANY` responses are also minimised by many servers now (returning a minimal subset instead of everything).
3. **Absorb at the victim edge.** Anycast distribution (the same service announced from many sites, so the flood divides), upstream scrubbing services that discard the response flood before it reaches the victim's link, and sheer over-provisioning. This is mitigation, not cure — the same posture as #31's scrubbing.
4. **The pattern to notice:** DNS is the textbook amplifier but not the only one — NTP, SSDP, CLDAP, and memcached (which briefly offered factors in the *thousands*) all share the recipe: **connectionless protocol + forged source + small request/large response + open servers**. Audit any UDP service against those four ingredients and you have predicted the next amplifier before it is used.

**Thread:** #31 filled a table by exploiting commitment-before-proof over TCP; #38 fills a pipe by exploiting answer-without-verification over UDP, and pays for its traffic with other people's bandwidth. Both are the resource-exhaustion family, and both fixes rhyme: make the sender prove something before the system spends something.

---

## Memory Map — #38 UDP/DNS Amplification (tiny)

```
#38 UDP/DNS AMPLIFICATION — small question, giant answer,
    sent to someone else
  three simple ideas:
  1. FAKE RETURN ADDRESS: DNS runs on UDP = postcards.
     nobody checks the "from" address is true (#32).
     attacker writes the VICTIM'S address there.
  2. AMPLIFICATION: tiny question (~60 bytes, "tell me
     EVERYTHING about this name") → huge answer (~3,000+
     bytes). attacker spends 1, victim receives ~50.
  3. REFLECTION: thousands of open DNS servers get the
     postcards at once; all mail their parcels to the
     victim. his pipe fills, real visitors can't get in.
     site down — attacker only whispered.
  story: "send your biggest catalogue to [victim's house]"
  x 10,000 shops. shops did nothing wrong.
WHY UDP: no handshake, no "are you really there?" check.
  TCP (#31) would fail the trick — fake address can't
  answer the handshake.
WHY HARD TO FIGHT: flood comes from real honest servers;
  attacker invisible, his name is on nothing.
FIX
  BCP 38: providers check outgoing packets carry their
    own customers' real addresses — kills the fake postcard
  close/limit open resolvers: answer only own customers,
    slow down big answers (rate limiting)
  victim side: bigger pipe + cleaning (scrubbing) services
    — treats the flood, not the cause
ONE LINE: make other people's servers shout at the victim;
  you only whisper, with his address on it.
NEIGHBOURS: #31 SYN Flood · #32 IP Spoofing · #39 BGP
```
