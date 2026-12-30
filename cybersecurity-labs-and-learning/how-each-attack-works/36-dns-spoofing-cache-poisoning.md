# Lesson 36 — DNS Spoofing / Cache Poisoning [Network]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**The phone book every connection consults first**
Before any connection in this course existed, something quieter happened: your machine asked **DNS** — "what is the IP address of `bank.example`?" — and believed the answer. DNS is the internet's phone book, and nearly every attack delivery in the real world begins by controlling what it says, because the victim then *walks to the attacker voluntarily*: correct name typed, correct-looking site reached, wrong machine entirely. There are two places to plant the lie, and they have different scales:

**Shape 1 — DNS spoofing (lie to one victim, in real time)**
On a path the attacker can already touch (the #34 middle, a hostile Wi-Fi, a rogue resolver), the victim's DNS query is visible — and a query is a race the attacker is positioned to win. The attacker fires back a **forged reply — "bank.example is at *my* address" — before the real resolver's answer arrives**. The victim's machine takes the first plausible answer and discards the late, true one. One victim, one query at a time, but total for that victim: every name they look up can be redirected while the position holds. Notice this is #29's race condition in protocol clothing: *first answer wins* is a timing rule, and the attacker is simply closer.

**Shape 2 — DNS cache poisoning (lie to a resolver, inherit its city)**
The bigger prize is not a victim — it's the **recursive resolver** (your ISP's, your company's, a public one like 8.8.8.8) that answers queries *for thousands of users* and **caches** each answer for its TTL (time-to-live). Poison that cache once and every user of that resolver gets the lie, from a trusted source, until the entry expires. The classic mechanics, historically: a resolver's outgoing query carried only a **16-bit transaction ID** as its "proof" that a reply matches — about 65,000 possibilities. The attacker tricks the resolver into asking about a name, then **floods it with forged replies guessing the ID** (and, in the pre-2008 design, could retry endlessly by asking for endless sibling names — `aaa.bank.example`, `aab.bank.example`… — each a fresh lottery ticket, with the forged reply also helpfully "correcting" the address of the bank's nameserver itself, the Kaminsky variation). Guess right once before the genuine answer lands and the lie is cached for hours. Dan Kaminsky's 2008 disclosure of how practical this was — and the internet-wide patch day it forced — is one of the great coordinated-fix stories in security history.

**Why the lie pays even in a TLS world**
Redirecting the victim to the attacker's machine doesn't break TLS (#35): the attacker's fake bank can't present a valid certificate for the real bank's name, so a careful browser stops there. The poisoning still buys plenty:
- **Everything not TLS-protected** — plain-HTTP sites, email delivery (mail routing is DNS-driven and historically far less encrypted — forged MX records reroute a company's *incoming mail* through the attacker), software updates fetched over HTTP, IoT chatter.
- **The phishing stage with the real name on it** — the victim typed the true address; the fake site is one certificate warning (or one look-alike login page on plain HTTP) away from harvested credentials, and #35 showed how often the human overrides the warning.
- **Denial of service** — point a name at a dead address and the service vanishes for every user of the poisoned resolver, no flood required.

**The fix — make replies provable and the lottery unwinnable**
1. **DNSSEC:** the phone book gets *signatures*. Each DNS zone cryptographically signs its records, and resolvers validate the chain of signatures up to a trusted root — a forged reply, however fast or lucky, fails validation because the attacker can't produce the zone's signature. This is the real fix, and it mirrors #27's rule: the answer must carry *proof*, not just arrive first. (Deployment is partial — validation is common at big resolvers; signing is still spreading.)
2. **Lottery-hardening (the 2008 patch):** randomise the transaction ID *and* the source port (another ~16 bits) *and* the query's capitalisation (0x20 encoding) — multiplying the guess space from thousands to billions, turning a minutes-long attack into an impractical one. Defence by making #28's numbers big, again.
3. **Encrypted DNS (DoH/DoT):** the victim↔resolver hop travels inside TLS, so a local middle (#34/#35) can neither read the queries nor race forged replies into them — kills Shape 1 on hostile networks (and, per #33, hides the site-name metadata too).
4. **TTL and cache hygiene + resolver diversity:** short-lived trust, anomaly detection on answer changes — mitigations, not cures, around the edges.

**Thread:** #34 poisoned a *notebook in one machine*; #36 poisons the *shared phone book*, and the blast radius follows the cache: one lie, served to thousands, by a source they were right to trust — for every lesson so far, scale has been the multiplier (one resolver > one victim, one CA > one site, one cache > one user, #24). Directories are force multipliers for truth, which is exactly why they are force multipliers for lies.

Next is **#37 — DNS Tunneling [Network]**: the phone book abused in the opposite direction — not lying in DNS, but *smuggling through* it: hiding whole data streams inside DNS queries and answers, the one channel even locked-down networks leave open.

---

## Follow-up — "the query goes to my resolver; how can somebody else answer it?" (user asked)

A fair challenge, and the answer has three moving parts — all of them earlier lessons arriving at once.

**1. The attacker can see the question.** A classic DNS query is an ordinary unencrypted UDP packet, and on a local network it physically passes the attacker: on Wi-Fi it is in the air around them (#33 — the radio hop is a shared medium, and on a network whose password they hold, or via #34's ARP poisoning on a wired/switched LAN, they stand directly in the path). Inside that visible query packet sits everything a reply needs to look right: the name asked about, the **transaction ID**, and the **port** the victim is listening on for the answer.

**2. A "reply" is accepted on paperwork, not on identity.** The victim's machine matches an incoming reply to its open query by checking fields: did it arrive at the right port, does it carry the right transaction ID, does it claim to be *from* the resolver's address, does it answer the name that was asked? Every one of those is a **field in a packet the sender fills in** (#32's rule — a claim, not a fact). The attacker writes the resolver's IP in the source field, copies the ID and question from the query they just saw, puts their own IP in the answer — and the packet passes every check the victim performs, because the checks are all "does the paperwork match?", never "are you really the resolver?" (Nothing in classic DNS lets the resolver *prove* itself — no signature, no key. That absence is the whole vulnerability; DNSSEC and DoH/DoT in the fix list exist to add exactly that proof.)

**3. The attacker is closer, so the forgery wins the race.** The real resolver is across the internet — its genuine reply is tens of milliseconds away. The attacker is in the same room: their forged reply can be fired within a fraction of a millisecond of *seeing the query*. The victim takes the first matching answer and, when the genuine reply arrives a moment later, discards it — the question is already closed. The attacker doesn't need to stop the real answer; they only need to beat it (#29: first plausible answer wins, and the attacker is simply closer).

**Two variations where no race is even needed:**
- **The attacker handed you the resolver.** When your device joins a network, DHCP tells it which resolver to use. On a hostile network (rogue access point, compromised router), that instruction itself points to the *attacker's* resolver — every query is then answered by the attacker as a matter of routing, no forgery or racing involved. (Same family as #34: whoever controls the local setup controls the defaults.)
- **The attacker is the access point** (an "evil twin" café AP with the same name as the real one): your queries pass through their machine by design — they don't intercept the conversation, they *are* the post office.

And the boundary, to keep it honest: this is the **local** shape. An attacker with no position on your network or path cannot see your query, cannot learn its ID and port in time, and cannot race the resolver — which is why Shape 2 (poisoning the resolver itself, upstream) exists as the internet-scale version, and why it had to win a lottery instead of a footrace.

---

## Follow-up — "the redirected site presents its own certificate, and the name won't match — so TLS stops it. Right?" (user asked)

**Right — the user's model is correct**, and it is worth stating precisely *why*, because the mechanism is the whole defence:

- The name in the address bar is the name the user typed — DNS poisoning changes *where the name points*, never the name itself. So the browser connects to the attacker's machine but still demands: **"show me a certificate valid for `bank.example`"** (the hostname check is against the name in the URL, which is the name the user sees).
- The attacker can trivially get a valid certificate for a name *they* own (`attacker-example.com`) — useless here, because the browser is not asking about that name.
- The attacker **cannot** get a trusted certificate for `bank.example`: a certificate authority issues one only after the requester proves control of that domain (answering a challenge served from the domain's real server or its real, registrar-level DNS). Poisoning some resolver's *cache* gives no such control — the CA does not consult the victim's poisoned resolver when checking. So the attacker's options collapse to: present their own domain's certificate (**hostname mismatch** warning), or a self-signed certificate naming `bank.example` (**untrusted issuer** warning). Either way the browser stops with a full-page warning and no padlock. This is exactly the wall #35 described: *the middle is worthless against TLS unless identity verification fails.*

**Where the attack still gets paid despite this (the honest edges):**
1. **Plain HTTP** — no certificate exists, so no check ever happens. Sites and services still on HTTP (and first-visit redirects, #35's sslstrip opening) sail straight into the fake. HSTS/preload exists to close precisely this door for participating sites.
2. **The human override** — the warning appears and the user clicks through it (#35). The system worked; the person waived it.
3. **Apps that don't validate** — the mobile/IoT failure from #35: software that skips hostname verification accepts the attacker's certificate silently. The browser's discipline is not universal.
4. **Email and non-web traffic** — MX-record poisoning reroutes *mail*, where TLS has historically been opportunistic (sent if available, silently skipped if the path is interfered with), so the certificate wall often never gets built.
5. **The exotic escalation — attacking the CA's own checks:** researchers have demonstrated poisoning/hijacking the *CA's* view of a domain during its control check (via BGP/DNS manipulation aimed at the validator), occasionally obtaining a genuinely valid certificate for a victim name. Rare, hard, nation-state-or-research-grade — but it is the reason this edge is "the wall holds," not "the wall is absolute."

So the complete sentence is: **DNS poisoning controls where you go; the certificate system controls whether you believe what you find there** — and the attack succeeds in the gap between the two, which today is mostly HTTP, mail, broken apps, and clicked-through warnings.

---

## Follow-up — "everything not TLS-protected… what does this list mean?" (user asked)

That sentence was the list of what DNS poisoning *still buys* even though TLS protects the web — item by item, plainly:

**1. Plain-HTTP sites.** Some sites still serve pages over HTTP, with no encryption and no certificate at all. There is no name-check to fail because there is no certificate to check — the victim's browser connects to the attacker's fake site and it simply *works*: full fake login page, full content control. The certificate wall from the previous follow-up only exists where TLS exists; here it was never built.

**2. Email delivery and MX records.** DNS doesn't only map names to web servers. A domain's **MX records (Mail eXchange)** are the DNS entries that say *"mail for this company goes to THIS server."* When anyone sends email to `@company.example`, their mail server looks up the MX records to know where to deliver. If those records are poisoned, the world's mail for that company is delivered to the **attacker's mail server first**. Email between servers is the weak part: server-to-server encryption (STARTTLS) has historically been *opportunistic* — used if it works out, silently dropped if it doesn't — so the attacker can often receive the mail readable, copy it, and then **forward it on to the real server**, so delivery still happens and nobody notices anything missing. Invoices, password-reset emails, contracts — all passing through the attacker's hands, company-wide, from one poisoned record.

**3. Software updates fetched over HTTP.** Plenty of software (historically a lot of it, and still plenty of cheap/embedded software) checks for updates like this: look up the update server's name in DNS, download the update file over plain HTTP. Poison the name, and the program downloads the "update" from the **attacker's** server. If the program also skips verifying a cryptographic signature on the update — many did, some still do — it then *installs and runs the attacker's code as a trusted update*. This is the most severe item on the list: not fake content, but the victim's own machine voluntarily installing the attack. (Well-built updaters sign their packages, which is why this is now mostly an old/cheap-software disease — the signature check is the certificate wall, rebuilt for files.)

**4. IoT chatter.** Smart devices — cameras, thermostats, sensors, plugs — constantly talk to their makers' cloud servers, found via DNS, and a large share of that traffic uses **unencrypted or barely-checked protocols** (plain MQTT, proprietary HTTP calls, no certificate validation — #35's broken-app family, in hardware that is rarely updated). Poison the names those devices look up and their traffic — readings, commands, sometimes video and credentials — flows to the attacker, and the attacker can send commands *back* as if they were the cloud. Nobody is watching a thermostat's browser warnings; there is no browser and no human in that loop at all.

**The one line under all four:** TLS built a wall around *browsers visiting websites*. A great deal of the internet's traffic was never a browser visiting a website — mail moving between servers, programs fetching updates, devices phoning home — and DNS poisoning pays wherever that wall was never built or is only half-built.

---

## Follow-up — DNSSEC explained (user asked)

**Start with the problem it solves.** Classic DNS has no proof anywhere: a reply is believed because its paperwork matches (the earlier follow-up). DNSSEC bolts **digital signatures** onto DNS so a reply can be *verified*, not merely matched. Nothing about the questions or answers is hidden — DNSSEC is about **truth, not secrecy** — and that distinction matters at the end.

**The pieces, in order:**

1. **Zones.** DNS is divided into zones — chunks of the phone book under one management: the root zone (`.`), each TLD zone (`.com`), each domain's zone (`bank.example`). Every zone that adopts DNSSEC generates a **key pair** (the public-key machinery of #46/#47): a private key it keeps secret, and a public key it publishes *inside DNS itself* as a record called **DNSKEY**.
2. **Signing.** The zone uses its private key to **sign each set of records** — the signature travels with the answer as an extra record (**RRSIG**). Anyone can check the signature with the zone's public key: if even one character of the answer was changed or invented, the check fails. The attacker racing a forged reply (#36, Shape 1) or flooding a resolver with lottery guesses (Shape 2) now faces a different game entirely: speed and luck no longer matter, because a forged answer **cannot carry a valid signature** — they don't have the zone's private key, and there is no way to compute one from the answers flying by.
3. **The chain of trust — who vouches for the key?** A sceptic's question: "the attacker could just invent a key pair too, sign lies with it, and publish *their* DNSKEY." Correct — so the public key itself must be vouched for, and DNSSEC builds a ladder: the **parent zone signs a fingerprint of the child's public key** (published in the parent as a **DS** record). `.com` vouches for `bank.example`'s key; the **root** vouches for `.com`'s key; and the root's key is the one anchor resolvers are configured to trust from the start. A validating resolver walks the ladder — root → TLD → domain — checking each signature and each vouch, and only then trusts the final answer. One unbroken chain from a known anchor to the record in hand: the same architecture as TLS certificates (#35), applied to the phone book. Break any rung — a missing or wrong signature anywhere — and the answer is rejected as **bogus**, not merely doubted.
4. **What the resolver does with that.** Your ISP/public resolver (the validating resolver) performs this check on answers it receives, and simply **does not pass on** answers that fail — your machine gets an error instead of a lie. The poisoning is stopped at the resolver even if the forged reply arrived first and guessed everything right.

**What DNSSEC does NOT do (the honest boundaries):**
- **No secrecy.** Queries and answers still travel readable — a sniffer (#33) still sees which names you look up. Privacy is the other fix's job (DoH/DoT encrypts the hop to the resolver). Signatures prove the letter is genuine; they don't seal the envelope.
- **It only protects signed zones.** If a domain hasn't signed, there is nothing to validate — the resolver falls back to believing paperwork, exactly as before. And if the *resolver* doesn't validate, the signatures are ignored. Hence the lesson's "deployment is partial": validation is now switched on at most big resolvers, but a large share of domains still haven't signed, and each unsigned domain remains poisonable.
- **It doesn't vouch for the last hop by itself.** Your machine usually trusts its resolver's verdict rather than validating itself — which is why DNSSEC pairs naturally with DoH/DoT: signatures guarantee the resolver *got* the truth, encryption guarantees the truth reaches *you* unaltered.

**One-line version:** DNSSEC turns every DNS answer from "trust me, I arrived first" into "check my signature, and check who vouched for the key that made it, all the way up to the root." Forgery stops being a race or a lottery and becomes a mathematics problem the attacker cannot solve.

---

## Memory Map — #36 DNS Spoofing / Cache Poisoning (tiny)

```
#36 DNS SPOOFING / POISONING — lie in the phone book
  every connection starts with a DNS question: "IP for
  bank.example?" — and the asker believes the answer.
  control the answer and the victim walks to you
  voluntarily: right name typed, wrong machine reached.

SHAPE 1 — SPOOFING (one victim, real time)
  attacker on the path (#34 middle, hostile Wi-Fi) sees
  the query and races a forged reply: "bank.example is
  at MY address." FIRST plausible answer wins; the true
  one arrives late and is discarded. = #29's race, in
  protocol clothing — the attacker is simply closer.

SHAPE 2 — CACHE POISONING (one resolver, a city's users)
  recursive resolvers CACHE answers (TTL) for thousands.
  poison once → the lie is served by a trusted source
  until expiry. classic mechanics: the only "proof" on a
  reply was a 16-bit transaction ID (~65k options).
  flood forged replies guessing the ID; endless sibling
  names (aaa.bank.example…) = endless lottery tickets;
  Kaminsky 2008: forged reply could also rewrite the
  bank's NAMESERVER address itself → coordinated
  internet-wide patch day.

PAYS EVEN WITH TLS (fake bank has no valid cert, #35 —
  but…): plaintext services · EMAIL (MX records reroute
  a company's incoming mail) · HTTP updates/IoT · the
  phishing stage with the REAL name typed (one warning
  click from harvest, #35) · DoS by pointing at a void.

FIX
  DNSSEC: records carry SIGNATURES, validated in a chain
    to a trusted root — first-and-fastest no longer wins,
    provable does (#27's rule). partial deployment.
  lottery-hardening (2008 patch): random ID + random
    source PORT + 0x20 case randomness — guess space from
    thousands to billions (#28: make the numbers big)
  encrypted DNS (DoH/DoT): query hop inside TLS — no
    local middle can read or race it; kills Shape 1 and
    hides site-name metadata (#33)
  short TTLs, answer-change anomaly detection: mitigation

THREAD: #34 poisoned one machine's notebook; #36 poisons
  the SHARED book. scale is the multiplier — directories
  amplify truth, so they amplify lies (cf. #24, #35's CAs).
NEIGHBOURS: #24 Web Cache Poisoning (same sin, web layer)
            · #37 DNS Tunneling (smuggling THROUGH DNS)
```
