# Lesson 33 — Packet Sniffing [Network]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**The passive attack: send nothing, forge nothing, just listen**
Everything so far in the network block *sent* something — floods, forged addresses. Sniffing sends **nothing at all**. A network interface normally receives only frames addressed to it and politely ignores the rest. Put it in **promiscuous mode** and it keeps *everything it can see* — and on the right vantage point, what it can see is other people's conversations: a tool like Wireshark or tcpdump then reassembles the packet stream into readable requests, responses, emails, files. The victim's traffic is bit-for-bit genuine; the attack is that a copy of it lands in the wrong hands. This is why sniffing is the purest **confidentiality** attack in the course — no integrity broken, no availability touched, just secrecy gone.

**Where a sniffer can actually sit (the vantage question decides everything)**
- **Old shared Ethernet / hubs:** every frame was delivered to every port — any machine on the segment saw all traffic. This is the textbook picture, and mostly history.
- **Modern switched networks:** a switch learns which port each machine lives on and delivers frames only there, so a passive sniffer on a normal port sees mainly its own traffic plus broadcast noise. Sniffing didn't die; it moved: attackers first *become* the path (#34 ARP spoofing puts the attacker's machine in the middle of the flow — sniffing is usually what they do once they're standing there).
- **Wi-Fi:** radio is a shared medium by physics — anyone in range receives every frame in the air. On open networks that's readable traffic; on WPA2/WPA3 networks it's encrypted, but with the network password (a café's, printed on the wall) plus capturing a client's handshake, an eavesdropper can derive that client's session keys and decrypt *their* traffic — a shared password is a shared secret with every stranger in the room.
- **Privileged positions:** a compromised router, a tapped link, a malicious or compelled ISP/network operator, a cloud or corporate vantage point. At this level sniffing needs no trick at all — the traffic simply passes through the listener's hands. This is the nation-state shape of the attack, and the reason "the network is trusted" stopped being an acceptable assumption.

**What plaintext gives away (why this used to be catastrophic)**
In the unencrypted era, sniffing one busy segment harvested **passwords in clear text** (telnet, FTP, HTTP basic auth, POP email — whole protocols that simply put credentials on the wire), session cookies (#10's theft, passively), email contents, files, everything. One quiet listener, zero packets sent, total compromise of everyone sharing the wire — and **undetectable in principle**: a purely passive receiver emits nothing, so no log, no anomaly, no trace. You cannot detect listening; you can only make listening worthless.

**The fix — encryption, which changes what a captured packet is worth**
The defence is not catching sniffers; it's **TLS everywhere** (and SSH instead of telnet, SFTP instead of FTP, HTTPS instead of HTTP — the protocol upgrades of the last two decades are, in large part, this lesson being applied). With TLS, the sniffer still captures every packet — promiscuous mode works fine — but the payload is ciphertext: they learn **metadata** (who talks to whom, when, how much, which server's IP, often the hostname via SNI/DNS) and nothing of the content. The envelope is still addressed in public; the letter inside is sealed. That residue is real — metadata analysis is its own discipline — but the catastrophe (passwords and content in the clear) is over wherever encryption is actually on.

Supporting layers, honestly ranked:
1. **Encryption first, everywhere, by default** — including *inside* corporate/cloud networks, because the privileged-position sniffer lives there too ("zero trust" is largely this sentence, institutionalised).
2. **Switched networks + port security** — raises the bar from "anyone on the segment" to "must first pull off #34."
3. **Encrypted DNS (DoH/DoT) and ECH** — shrinking the metadata residue (the visible hostname problem) that plain TLS leaves behind.
4. **Wi-Fi hygiene:** WPA3, per-user/per-room passwords where it matters, and treating any shared-password network as a public wire — because it is one.

**Detection:** as said — essentially impossible against a truly passive listener. The detectable attacks are the *active preludes* (ARP spoofing's odd duplicate addresses, rogue access points, unexpected new devices) — one more reason #34 gets its own lesson: the moment sniffing needs help, the help can be seen.

**Thread:** the network block so far: #31 attacks availability, #32 attacks the truth of an address, #33 attacks secrecy itself — and its fix is the reason the next block exists at all: nearly everything after this point in Priority 2 is **cryptography deciding what a captured, forged, or replayed packet is worth.**

Next is **#34 — ARP Spoofing [Network]**: the active step that puts the attacker in the middle on a local network — lying about which machine is the gateway, so the victim's traffic voluntarily flows through the attacker's hands. Sniffing with an address.

---

## Follow-up — "but my Google traffic is TLS-encrypted; what exactly can the café listener decrypt?" (user asked)

The user's model is correct — and it doesn't contradict the lesson, because there are **two different encryptions wrapped around the same traffic, like two envelopes**, and the café attack only opens the outer one.

**Envelope 1 — the Wi-Fi layer (WPA2), device ↔ access point.** This protects the radio hop only, and in a café it is weak *by design of the password system*, for a concrete mechanical reason:
- The network password is turned into a master key (the PMK, derived from password + network name). **Everyone who knows the password can compute the same PMK** — it's a shared secret, not a personal one.
- When your phone joins (or rejoins), it and the access point run a short **handshake** (the WPA2 4-way handshake) in the open air: they exchange two random numbers (nonces) and each other's hardware addresses, and mix those with the PMK to build your session's actual encryption keys (the PTK). The handshake itself is **not secret** — anyone in range can record it.
- So a listener who (a) knows the café password and (b) recorded *your* handshake has every ingredient of *your* session keys: password → PMK, plus the captured nonces and addresses → PTK. They can decrypt your Wi-Fi frames offline, at leisure. (This is also why forcing a victim to reconnect — a "deauth" nudge — is a standard prelude: it makes the handshake happen again so it can be captured.)
- WPA3 changes exactly this step (a different join protocol, SAE): even with the password and a recorded handshake, a listener **cannot** derive your session keys — each session's keys are genuinely private. That improvement exists precisely because of the weakness above.

**Envelope 2 — TLS, device ↔ Google.** This is the encryption the user is thinking of, and it is **not touched** by any of the above. Your TLS session keys are negotiated between your phone and Google's server using public-key mathematics (#46/#47's material): the Wi-Fi password is not an ingredient, the access point is not an ingredient, and a recording of the exchange does not let anyone recompute the keys. So after the café listener unwraps Envelope 1, what they hold is… your **TLS ciphertext**, plus metadata: that your phone is talking to a Google server, when, and how much. The letter is still sealed; they removed the outer envelope and read the address on the inner one.

**So what does the café listener actually get, end to end?**
- On an **open** network (no Wi-Fi password at all): no Envelope 1 — they see raw packets directly, which still means TLS ciphertext + metadata for any HTTPS traffic, but **plaintext for anything not TLS-protected** (stray HTTP, some app traffic, unencrypted DNS lookups — the classic leak: the *names* of sites you visit, visible in DNS queries and in TLS's own server-name field, even though page content stays sealed).
- On a **WPA2 café network** (password on the wall): Envelope 1 exists but they hold its key (password + your handshake), so the position is exactly the same as the open network — TLS is the only real wall.
- On **WPA3** or a network whose password they don't know: Envelope 1 holds too, and they get almost nothing.

**The sentence that keeps the two layers straight:** the Wi-Fi password protects you from people *without* the password; TLS protects you from *everyone on the path*, including people with it. Your safety on public Wi-Fi was never the café's encryption — it is the end-to-end encryption between your device and each server, which no one in the room is a party to.

---

## Memory Map — #33 Packet Sniffing (tiny)

```
#33 PACKET SNIFFING — send nothing; just listen
  an interface normally keeps only frames addressed to it.
  PROMISCUOUS MODE keeps everything it can see; tools like
  Wireshark reassemble it into readable conversations.
  the traffic is genuine — the attack is the COPY landing
  in the wrong hands. pure CONFIDENTIALITY attack.

WHERE A SNIFFER CAN SIT (vantage decides everything)
  old hubs: every frame to every port — the textbook picture
  switched LAN: switch delivers only to the right port, so
    passive sees mostly its own → attackers first BECOME the
    path (#34), then sniff from the middle
  Wi-Fi: radio is shared by physics. open net = readable.
    shared-password WPA: password + captured handshake can
    decrypt a client's session — a café password is shared
    with every stranger in the room
  privileged positions: compromised router, tapped link,
    operator-level access — no trick needed, traffic passes
    through the listener (the nation-state shape)

WHAT PLAINTEXT GAVE AWAY (the unencrypted era)
  passwords on the wire (telnet/FTP/HTTP basic/POP), session
  cookies (#10 passively), mail, files — total compromise,
  and UNDETECTABLE in principle: a passive receiver emits
  nothing. you cannot catch listening; you can only make
  it worthless.

FIX = ENCRYPTION (change what a captured packet is worth)
  TLS everywhere, SSH not telnet, HTTPS not HTTP. sniffer
  still captures everything — but payload is ciphertext.
  what still leaks: METADATA — who, when, how much, which
  server, often the hostname (SNI/DNS). envelope public,
  letter sealed.
SUPPORT: encrypt inside networks too (zero trust = this,
  institutionalised) · switching + port security (forces
  the attacker to attempt #34 first) · encrypted DNS/ECH
  shrink the metadata · WPA3 + treat shared-password Wi-Fi
  as a public wire — because it is one

DETECTION: ~impossible vs a truly passive listener. the
  ACTIVE preludes are visible (ARP lies, rogue APs) — which
  is why the prelude gets the next lesson.

THREAD: #31 availability · #32 truth of an address · #33
  secrecy. its fix is why the rest of Priority 2 is crypto.
NEIGHBOURS: #34 ARP Spoofing (becoming the path) · #35 MITM
            (sniffing + altering, once you're in the middle)
```
