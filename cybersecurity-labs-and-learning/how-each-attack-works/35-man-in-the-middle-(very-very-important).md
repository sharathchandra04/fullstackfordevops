# Lesson 35 — Man-in-the-Middle (MITM) [Network]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**Not a technique — a position, and the position is the prize**
Every previous network lesson was a *way of getting somewhere*: #33 found a listening post, #34 seized the relay seat on a LAN, #32 faked an address. **Man-in-the-middle is the name for the seat itself**: an attacker positioned *between* two parties who each believe they are talking directly to the other, while in fact both are talking to the attacker, who relays (and can read, record, and edit) everything between them. Two separate half-conversations, stitched together by the one participant neither side intended. Whenever you hear "MITM," the first question is never "what did they do?" — it's "**how did they get into the middle, and what is the middle worth on this protocol?**" The first half is other lessons (#34, rogue Wi-Fi, DNS lies #36, a compromised router or proxy, a malicious VPN). This lesson is the second half.

**What the middle is worth — three escalating powers**
1. **Read (passive MITM):** if the traffic is plaintext, the middle is #33 with a guaranteed seat — credentials, cookies, content. If it's TLS, the middle reads only metadata and ciphertext (#33's two envelopes: the middle is *inside* envelope 1's world, outside envelope 2).
2. **Edit (active MITM):** the relay can modify in transit — swap a file download for a malicious one, change an account number on a payment page as it renders, inject scripts into plaintext pages, strip security features. On plaintext, editing is undetectable because nothing checks integrity.
3. **Impersonate each side to the other:** the full form — the attacker doesn't just relay the *real* conversation, they *terminate* it: the victim's connection ends at the attacker (who pretends to be the server), and the attacker opens their *own* connection to the real server (pretending to be the victim). Now there is no single conversation to protect; there are two, and the attacker is a legitimate endpoint of both. This is the form that matters against TLS, so it's where the lesson turns.

**MITM vs TLS — the certificate system is the whole ballgame**
TLS was designed with the middle in mind: even if an attacker relays every byte, they can't read or edit because they don't hold the session keys (#33). The *only* way to terminate TLS at the middle is to present the victim with a **certificate for the server's name** that the victim's device accepts. So MITM-against-TLS reduces to one question: **can the attacker get a believable certificate in front of the victim?** The ways that has happened, in honest order of frequency:
- **The victim is talked into it:** a fake certificate triggers a browser warning — and the attack succeeds when the user clicks through it. The warning *is* the security system working; the human is the override. (Corporate and café portals train users into exactly this click.)
- **A trusted root is compromised or coerced:** devices ship trusting ~100+ certificate authorities; if *any one* of them is breached or pressured into issuing a certificate for a name it shouldn't (the 2011 DigiNotar breach is the landmark — forged Google certificates used for real interception), the attacker holds a certificate every browser accepts silently. The web's TLS trust is a chain whose strength is its *weakest* CA.
- **A root is installed on the device:** corporate inspection proxies and some "security" software install their own root CA on managed devices, deliberately making themselves a permanent, sanctioned MITM — the same machinery, with permission slips. It works, and it concentrates risk: that root's key is now a master key to the device's TLS.
- **The app forgets to check:** mobile and IoT apps that accept any certificate, skip hostname verification, or implement their own broken validation — #14's validation-failure family, at the TLS layer. Against such an app, a café middle needs nothing but a self-signed certificate and the victim's own software waves it through.

**Downgrade — the middle's other favourite move**
If the middle can't break the encryption, it tries to stop the encryption from happening: intercept the victim's *first, unencrypted* step (the plain-HTTP request, the "please upgrade to HTTPS" redirect) and **strip the upgrade** — the victim stays on HTTP to the attacker, while the attacker speaks HTTPS to the server (this exact tool was famously called *sslstrip*). Each side sees a working connection; only the victim's half is naked. The counter is **HSTS**: a server instructing browsers "never speak to me unencrypted, ever, including the first time" (preloaded into browsers for major sites) — the upgrade stops being a negotiable step the middle can delete. Generalised: **any negotiation that happens before authentication is a menu the middle gets to edit** — the same reason TLS itself now authenticates the entire handshake transcript, so downgrading the *protocol version or cipher* is detected when the handshake completes (#47 will cash this in).

**The defence stack, assembled**
1. **TLS with real validation** — certificates checked, hostnames matched, no click-through culture; apps using certificate **pinning** (trusting only the expected certificate/key for their server) go further and defeat even a rogue-CA certificate.
2. **HSTS (+ preload)** — kills the strip-the-upgrade opening.
3. **Authenticated handshake** — modern TLS signs the whole negotiation, so in-transit edits to the setup are caught at completion.
4. **Treat position as assumed:** the deepest defence is the #33 posture — design as if a middle *exists* (hostile Wi-Fi, curious ISP, corporate proxy): end-to-end encryption at the application layer where it matters, so the relay seat, however obtained, is worth metadata and nothing more.

**Thread:** #33–#34 built the middle; #35 names it and shows that against modern TLS the middle is a *boring* seat — ciphertext in, ciphertext out — **unless identity verification fails somewhere**: a clicked warning, a rogue CA, an installed root, an app that doesn't check. MITM is therefore less a network attack than a referendum on the certificate system — which is why the next lessons attack the directory that feeds the middle its victims.

Next is **#36 — DNS Spoofing / Cache Poisoning [Network]**: instead of lying about a machine's hardware address (#34), lie in the internet's phone book itself — answer "bank.example is at *my* address" before the real answer arrives, and the victim walks to the attacker's door voluntarily, no LAN required.

---

## Memory Map — #35 Man-in-the-Middle (tiny)

```
#35 MITM — not a technique, a POSITION
  attacker sits BETWEEN two parties who think they talk
  directly to each other. both talk to the attacker, who
  relays everything. first question is never "what did
  they do?" — it's "how did they GET the middle, and what
  is the middle WORTH on this protocol?"
  (getting there = #34, rogue Wi-Fi, DNS lies #36, bad VPN…)

THREE POWERS, ESCALATING
  READ: plaintext → everything (#33 with a guaranteed seat).
    TLS → metadata + ciphertext only (outside envelope 2)
  EDIT: modify in transit — swap downloads, change page
    content, inject scripts. plaintext can't detect it:
    nothing checks integrity
  IMPERSONATE: don't relay the conversation, TERMINATE it.
    victim's connection ends at attacker-as-"server";
    attacker opens its own to server-as-"victim". two
    conversations; attacker is a legit endpoint of both.

vs TLS: relaying bytes is worthless without session keys.
  the ONLY route in = present a certificate for the
  server's name that the victim accepts. so MITM-vs-TLS
  is a referendum on CERTIFICATES:
  · user clicks through the warning (the human override —
    portals train exactly this click)
  · a trusted CA is breached/coerced (DigiNotar 2011:
    forged Google certs, silently accepted everywhere —
    trust = the WEAKEST of ~100+ shipped CAs)
  · a root CA is INSTALLED on the device (corporate
    inspection proxies: sanctioned MITM, master-key risk)
  · the app doesn't validate at all (mobile/IoT classic —
    self-signed cert waved through; #14's family)

DOWNGRADE: can't break encryption? stop it starting.
  strip the HTTP→HTTPS upgrade (sslstrip): victim naked
  on HTTP, attacker talks HTTPS to the server. counter =
  HSTS (+preload): "never speak to me unencrypted, ever."
  rule: any negotiation BEFORE authentication is a menu
  the middle can edit — so modern TLS authenticates the
  whole handshake transcript (#47 cashes this in).

DEFENCE STACK
  real cert validation + no click-through culture ·
  certificate PINNING in apps (defeats even rogue CAs) ·
  HSTS · authenticated handshake · assume the middle
  EXISTS and make the seat worthless (end-to-end, #33)

THREAD: against modern TLS the middle is a boring seat —
  unless identity verification fails somewhere. MITM is a
  referendum on the certificate system.
NEIGHBOURS: #34 (one way in) · #36 DNS Spoofing (sending
            victims to the middle at internet scale)
```
