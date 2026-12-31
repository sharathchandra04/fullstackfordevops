# Lesson 39 — BGP Hijacking [Network]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

> Note: at the user's direction (2026-12-31), this lesson was first discussed in simple plain English only. The detailed technical version is to be added later, when he asks for it.

---

## The lesson in simple plain English

**What it is, in one line:** the internet has no central map. Every big network tells the others, "to reach these addresses, come through me" — and the others simply believe it. BGP hijacking is when a network announces a lie about that, and the world's traffic follows the lie.

**First, the simple picture of how the internet is built.**
The internet is not one big network. It is thousands of separate networks joined together — big companies like Google, Amazon, internet providers, universities, banks. Each one is like a small country with its own roads. When you send something to a computer in another "country," your packet must travel country to country until it arrives.

**So who decides the road?** There is no master map and no boss. Each network keeps its own map, and the maps are built by *announcements*: every network tells its neighbours, "I can reach these address blocks — and I can pass your packets to those other networks too." The neighbours listen, update their maps, and pass the news on. The system that carries these announcements is called **BGP** — think of it as the gossip system by which all the networks tell each other the roads. It runs completely on **trust**: when a network announces a road, nobody checks papers. The announcement is believed and spread around the world in minutes.

**Now the attack.**
1. A bad network (or a careless one — the honest mistake version happens too) announces: **"The addresses of this bank / this company? They live with me now. Send them through me."**
2. The neighbours believe it, update their maps, and tell *their* neighbours. The lie travels the whole world in minutes.
3. Now traffic meant for the victim starts flowing to the announcer instead. He is suddenly standing in the middle of the road — the same middle position as #35, but not on one office network: on the internet itself, for a whole block of addresses.
4. What he does with that position is his choice: **read** the traffic as it passes (if it is not encrypted), **drop** it (those addresses simply vanish from the internet — a blackout), **copy and forward** it onward so nobody notices anything except a small delay, or **answer it himself** — stand up a fake version of the victim's service at the real addresses.

**A true story, in simple words.** In 2008, a provider in Pakistan was ordered to block YouTube inside Pakistan. It announced to its own network, "YouTube's addresses live with me" — meaning: send YouTube traffic to me and I will drop it. But the announcement leaked out to the whole world. Within minutes, most of the planet's YouTube traffic was being sent to Pakistan, which could not carry it — and YouTube was down *worldwide* for about two hours. One small network's announcement, believed everywhere. Note: this famous case was a local order plus a mistake, not a foreign attack — which is exactly the point: the system believes announcements whether they are lies *or errors*.

**Why this one is frightening:**
- **The victim did nothing wrong and can change nothing at his own house.** His servers are fine, his locks are fine. The *roads of the world* were redrawn around him.
- **It can be aimed or it can be an accident**, and from the outside the two look the same at first.
- **Encryption is the only thing that survives it.** If the traffic is protected with TLS (#35), the man standing in the middle of the road sees sealed boxes, not letters. He can still drop the boxes — but he cannot quietly read or change them.

**How it is fought:**
1. **Networks check announcements against a registry of who truly owns which addresses** (this registry system is called RPKI) and refuse announcements that claim another owner's addresses. The fix exists — but like DNSSEC (#36), only part of the world uses it so far, and the checking only works where it is switched on.
2. **Networks filter what they accept from their neighbours** — a small customer network should never be believed when it announces it carries the whole world's roads.
3. **Watching the world's maps:** services constantly watch the announcements and raise an alarm when a block of addresses suddenly gets a new "owner" or a strange new road appears. You cannot always stop the lie instantly, but you can see it in minutes and shout about it.

**One line to remember:** DNS attacks lie about *where a name lives*; BGP attacks lie about *which roads lead there* — and the internet believes both, because both were built on trust.

Next is **#40 — Wireless Deauthentication [Network]**: from redrawing the world's roads down to one café — kicking people off a Wi-Fi network with a single forged message.

---

## Memory Map — #39 BGP Hijacking (tiny)

```
#39 BGP HIJACKING — lying about the roads of the internet
  the internet = thousands of separate networks ("countries")
  joined together. no master map, no boss.
  maps are built by ANNOUNCEMENTS: each network tells its
  neighbours "I can reach these addresses, come through me."
  the gossip system carrying this is BGP — and it runs on
  TRUST. announcements are believed, spread worldwide in
  minutes, papers never checked.
THE ATTACK
  1. a bad (or careless) network announces: "the victim's
     addresses live with ME now."
  2. neighbours believe it, update maps, pass it on.
  3. the world's traffic for those addresses flows to the
     announcer = man in the middle (#35) at INTERNET scale.
  4. his choice: read it (if unencrypted) · drop it (the
     addresses vanish = blackout) · copy + forward (nobody
     notices but a small delay) · answer it himself (fake
     service at the real addresses).
TRUE STORY: Pakistan, 2008 — a local order to block YouTube;
  the announcement leaked worldwide; the planet's YouTube
  traffic poured into Pakistan; YouTube down ~2 hours,
  everywhere. lie or error — the system believes both.
WHY IT'S FRIGHTENING: victim's own house is perfect; the
  ROADS were redrawn around him. and only TLS survives it —
  sealed boxes can be dropped, not quietly read.
FIX
  RPKI: registry of who truly owns which addresses;
    networks check announcements against it, refuse false
    claims (like DNSSEC #36: exists, only partly used)
  filter neighbours' announcements (never believe a small
    network carries the world)
  watch the maps: alarm when an address block gets a new
    "owner" — can't always stop the lie, can see it fast
THREAD: DNS lies about where a name LIVES (#36); BGP lies
  about which ROADS lead there. both built on trust.
NEIGHBOURS: #38 Amplification · #40 Wireless Deauth
```
