# Lesson 34 — ARP Spoofing [Network]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**First, the honest phone book ARP keeps (60 seconds of groundwork)**
On a local network, machines have two addresses: an **IP address** (the logical one — 192.168.1.5) and a **MAC address** (the hardware address burned into the network card — the physical machine's name on this wire). When your laptop wants to send a packet to the gateway (192.168.1.1), it knows the IP but the wire only delivers by MAC — so it asks the whole room, via broadcast: **"Who has 192.168.1.1? Tell me your MAC."** The gateway answers, your laptop writes the pairing into a small local table — the **ARP cache** — and sends its frames there for a while. That asking-and-answering protocol is **ARP**. Notice what it does *not* have: any way to prove the answer is true. ARP was designed in 1982 for a room where everyone was a colleague. It believes whoever answers, including answers to questions nobody asked.

**The attack: answering for someone else, continuously**
ARP spoofing (also called ARP poisoning) is the attacker **flooding the victim with forged ARP replies**: "192.168.1.1 — that's *me*" (with the attacker's MAC), sent again and again, unasked. The victim's cache updates obediently — most systems accept unsolicited ("gratuitous") ARP replies and overwrite the real pairing. Now the victim sends everything meant for the gateway to the attacker's machine instead. The attacker does the mirror-image lie to the gateway ("the victim's IP — that's me"), so replies flow back through them too, and **forwards everything onward** so nothing visibly breaks. Result: the attacker is standing in the middle of the victim's connection to the whole internet, with the victim's full cooperation — this is the vantage point #33 needed and couldn't get on a switched network. The switch is not fooled, by the way: it faithfully delivers frames to the MAC the victim *chose* to write on them. The lie happened one layer up, in the victim's own address book.

**What the middle position buys**
1. **Sniffing** (#33, upgraded): all the victim's traffic passes through — plaintext readable, encrypted traffic visible as metadata, exactly per #33's layers. On a café network this is strictly stronger than the passive position: it works per-victim, on demand, even picking one target.
2. **Tampering** (the bridge to #35 MITM): a relay who can read can also *edit* — swap a download for a malicious one on an unencrypted connection, inject content into plaintext pages, strip or downgrade protections on the way through. Reading is passive; the middle is an *active* seat.
3. **Denial of service:** skip the forwarding step and the victim's traffic goes into a hole — same poisoning, no relay, connection simply dies. The crudest use, and the easiest.
4. **Session theft:** cookies and tokens on any unencrypted flow through the middle are harvested as they pass (#10 again — every block of this course cashes out through the others).

**Why it works — the recurring sentence, LAN edition**
ARP replies are **claims** (sender-filled, #32's rule) that the receiver *stores and acts on* without verification, and — the extra twist — accepts even when **unsolicited**. A protocol that lets any participant rewrite everyone else's address books, at any time, with no proof, will be rewritten by the least honest participant. Also worth knowing: it only works **inside the local network segment** — ARP is never routed, so this is a same-Wi-Fi/same-LAN attack. The attacker must already be in the room (or have a foothold machine in it). It is a neighbour attack, not an internet attack.

**The fix — layers, because ARP itself can't be fixed in place**
1. **Static ARP entries** for critical pairings (the gateway) on important machines: a hand-written, unchangeable address book entry can't be poisoned. Works, doesn't scale beyond small, stable networks.
2. **Dynamic ARP Inspection (DAI)** on managed switches: the switch keeps the *true* IP↔MAC ledger (built from watching DHCP leases) and **drops ARP replies that contradict it**. The lie is stopped at the door by the one device that sees all ARP traffic. This is the real enterprise answer.
3. **Encryption above it all (the #33 answer, again):** TLS doesn't stop the poisoning — the attacker can still sit in the middle — but it makes the seat worth little: ciphertext to read, and tampering breaks the integrity checks. ARP spoofing on a fully-TLS world mostly degrades to DoS and metadata. (Notice the pattern: the protocol can't be secured, so the layers above it are.)
4. **Detection:** watch for the fingerprints — one MAC claiming to be several IPs, the gateway's MAC changing, duplicate-IP warnings, ARP replies arriving in floods. Tools (arpwatch and friends) exist precisely because these lies are *visible* — unlike #33's passive listener, the poisoner must keep shouting the lie to keep the cache poisoned, and shouting can be heard.

**Thread:** #32 said any sender-filled field is a claim; #34 is what happens when a whole protocol is built from claims *and keeps a notebook of them*. The network block's local trio is now complete: sniffing (listen), spoofing (lie about addresses at the IP layer), ARP poisoning (lie about addresses at the wire layer, and inherit the traffic).

Next is **#35 — Man-in-the-Middle [Network]**: not a single technique but the *position* itself — everything an attacker does once they are standing between two parties who think they're talking to each other, and the certificate system whose entire job is to make that position useless for TLS.

---

## Memory Map — #34 ARP Spoofing (tiny)

```
#34 ARP SPOOFING — poisoning the local address book
  GROUNDWORK: the wire delivers by MAC (hardware address),
  apps address by IP. ARP asks the room: "who has this IP?
  give me your MAC." answers go into the ARP CACHE.
  ARP (1982) has NO proof of anything. it believes whoever
  answers — including answers nobody asked for.

THE ATTACK: forged ARP replies, unasked, repeated:
  "192.168.1.1 (the gateway) — that's ME" (attacker's MAC).
  victim's cache overwrites the true pairing. mirror-lie to
  the gateway → both directions flow through the attacker,
  who FORWARDS everything so nothing looks broken.
  the switch isn't fooled — it delivers to the MAC the
  victim chose. the lie lives in the victim's address book.
  this is the vantage point #33 couldn't get by listening.

THE MIDDLE BUYS
  sniffing (#33 upgraded): per-victim, on demand
  tampering: edit/inject on unencrypted flows (→ #35)
  DoS: same poison, no forwarding — traffic falls in a hole
  session theft: cookies/tokens on plaintext flows (#10)

WHY: replies are CLAIMS (#32's rule) that get STORED and
  acted on, unverified, even when unsolicited. scope limit:
  ARP never routes — same LAN/Wi-Fi only. a neighbour attack.

FIX (ARP itself can't be fixed in place)
  static ARP entries for the gateway — unpoisonable, unscalable
  DYNAMIC ARP INSPECTION on the switch: the switch holds the
  true IP↔MAC ledger (from DHCP) and drops lying replies —
  the enterprise answer
  TLS above it: middle keeps the seat, loses the value —
    ciphertext + tamper-evident (cf. #33)
  detection: one MAC claiming many IPs, gateway MAC changing,
    ARP floods. the poisoner must KEEP SHOUTING the lie —
    and shouting can be heard (unlike #33's silence)

THREAD: a protocol built entirely of claims, that keeps a
  notebook of them, will be rewritten by the least honest
  participant in the room.
NEIGHBOURS: #33 (what the middle is FOR) · #35 MITM (the
            position, generalised) · #32 (claims, IP layer)
```
