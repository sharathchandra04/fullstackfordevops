# Lesson 37 — DNS Tunneling [Network]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**The one door every network leaves open — used as a tunnel**
#36 lied *in* DNS. #37 smuggles *through* it. Start from a fact of network life: almost every network, however locked down, must let **DNS queries out** — machines cannot work if they cannot resolve names, so port 53 (or DNS-over-HTTPS to a resolver) is the last channel anyone blocks. DNS tunneling hides a completely different conversation **inside** those permitted queries and answers. A compromised machine (or an insider's tool) inside the network and an attacker's server outside it exchange real data — commands coming in, stolen files going out — while every packet on the wire is, formally, just DNS.

**The mechanism — data rides inside the names themselves**
DNS gives the smuggler two cargo holds, one in each direction:

- **Up (queries carry data out):** a DNS query is a *name* — and the client chooses what name to ask about. So the malware encodes a chunk of stolen data into the name itself: `aGVsbG8td29ybGQ.attacker-example.com` — the long strange label is the payload (Base32/Base64-style encoding, since names allow only letters, digits, hyphens), and the suffix is a domain the attacker controls. The query travels the normal path — the victim's resolver dutifully forwards it toward the authoritative server *for that domain*, which is **the attacker's own server**. The attacker logs the name, decodes the label, and one slice of the file has left the building through the front door, in a protocol nobody blocked. Ask enough questions, ship anything — slowly, but surely.
- **Down (answers carry data in):** the attacker's server replies with records whose contents it also controls — classically **TXT records** (free-text fields, generously sized) or other record types — carrying encoded commands or payload chunks back to the malware. Query: "anything new for me?" Answer: the next instruction.
- Put the two together and you have a full **command-and-control channel** (#104's botnets use exactly this as one of their transports) plus a two-way exfiltration pipe — built entirely out of a protocol the firewall waved through because "it's just DNS."

**Why it works — three assumptions the defenders made**
1. **DNS is plumbing, not content.** Firewalls and proxies inspect web traffic, mail, file transfers; DNS was historically passed through unexamined because it was "just lookups." Tunneling is the discovery that a lookup channel with attacker-chosen names and attacker-written answers *is* a data channel — the bandwidth is small, but a password file, a key, or a command needs almost no bandwidth.
2. **The resolver does the delivery for you.** The infected machine never contacts the attacker directly — it talks to its *own legitimate resolver*, which forwards the query up the chain until it reaches the attacker's authoritative server. Direct-connection monitoring sees a machine talking to its normal DNS server and nothing else. The infrastructure of DNS itself is the courier (compare #36: there the resolver was the *victim* of a lie; here it is an unwitting accomplice).
3. **Nobody reads the names.** A query for `www.google.com` and a query for `aGVsbG8td29ybGQtdGhpcyBpcyBzZWNyZXQ.attacker-example.com` are the same protocol object. The tunnel hides in *what* is asked, and until defenders started reading names, nobody was looking there.

**The costs the attacker pays (why tunneling is a smuggler's channel, not a highway)**
Names are short (labels ≤63 characters, full name ≤253), answers are small, every "packet" is a full DNS round trip, and encoding inflates the data (~30–60% overhead). Real throughput is kilobits, not megabits — fine for keys, credentials, documents, commands; hopeless for video. Tunnels are also **noisy in aggregate**: a host making thousands of unique, high-entropy lookups to one obscure domain looks nothing like a normal machine, once anyone measures. Stealth here is about *low and slow*, not invisibility.

**Detection — the fingerprints are statistical, and they're strong**
- **Entropy and length of queried names:** legitimate names are words; tunnel names are long, random-looking encoded strings. A simple entropy/length score over DNS logs lights tunnels up.
- **Query volume per domain / per host:** one domain receiving hundreds of unique subdomains from one machine, none ever repeated (real names repeat and get cached; tunnel names are unique *by design* — each carries new data).
- **Record-type oddities:** heavy TXT (or NULL, or unusual types) traffic to a single domain — legitimate TXT use is sparse.
- **Newly registered / rare domains** with deep subdomain traffic, and no corresponding web traffic to anything the lookups supposedly enabled (the machine "resolved" ten thousand names and visited none of them).

**The fix**
1. **Force all DNS through your own resolvers** — block outbound port 53/853 except from the sanctioned resolvers, and govern DoH to approved endpoints. The tunnel needs its queries to *reach the attacker's authoritative server*; if the only path is your resolver, you own the checkpoint.
2. **DNS security monitoring / DNS firewalls (RPZ and analytics):** at that checkpoint, apply the fingerprints above — block known tunneling domains, alert on entropy/volume anomalies. This is the DNS equivalent of actually reading the mail instead of waving envelopes through.
3. **Response-size and record-type policies:** restrict exotic record types, cap answer sizes where feasible — shrink the down-channel.
4. **Endpoint defence remains the root:** tunneling is almost always *malware already inside* phoning home — the tunnel is its voice, not its entry. Preventing the compromise (and egress discipline generally — the "assume breach, watch what leaves" posture) is what keeps the tunnel from ever being dug.

**Thread:** the DNS pair is now complete and they are mirror images: #36 corrupts DNS's *answers* to misdirect victims; #37 abuses DNS's *questions* to move data. Both stand on the same foundation — DNS was built trusting and unexamined — and both fixes converge on the same sentence: **the phone book is a data channel, and it must be verified (#36) and watched (#37) like one.**

Next is **#38 — UDP/DNS Amplification [Network]**: the flood lessons return, weaponised arithmetic — a small spoofed question that makes a big honest server shout the answer at the victim.

---

## The same lesson in simple plain English (user asked for this version)

**What it is, in one line:** a bad program hides secret messages inside normal-looking DNS questions, so the data sneaks out of a locked network through the one door that is always open.

**Why DNS?** Every computer must ask DNS questions like "where is google.com?" — if a network blocks DNS, nothing works. So firewalls almost always let DNS pass. The attacker uses that free pass.

**How it works, step by step:**
1. A bad program is already inside a computer in the office. It has something to send out — say, a stolen password file.
2. It cannot send the file directly. The firewall would stop it.
3. So it cuts the file into tiny pieces and hides each piece inside a fake name, like this question: `piece-of-the-file.attacker.com` — "DNS, where is this address?"
4. The office DNS server passes the question along, as it always does. The question finally reaches the attacker's own server, because the name ends with the attacker's domain.
5. The attacker reads the name, takes the hidden piece out, and saves it. Question by question, the whole file walks out.
6. It also works in reverse: the attacker's server hides *orders* inside its answers, so the bad program receives commands the same way.

**Why it is hard to stop:** every single packet looks like a normal DNS question. Nothing is broken, nothing is forced. The data is hiding in *what is being asked*, not in any broken rule.

**How people catch it:** normal names are short and look like words — `google.com`, `bbc.com`. Tunnel names are very long and look like random letters, and one computer asks thousands of them, all different, all to the same strange domain. Once someone looks at the names, the tunnel is easy to see.

**How to stop it:** force all computers to use only the office's own DNS server, watch the questions there, and block the strange ones. And keep bad programs out in the first place — the tunnel is only the voice of a program that is already inside.

**One line to remember:** DNS tunneling is writing secret letters on the outside of envelopes that the guard always lets through.

---

## Follow-up — "who puts the bad program inside? Is it a hole, a tricked program, a virus?" (user asked)

Short answer: **all of those — because tunneling is not the break-in, it is only the phone call home after the break-in.** DNS tunneling answers one question: "the bad program is already inside — how does it talk to its owner without being seen?" The program itself can arrive by any road. The common ones:

1. **A tricked human (the biggest road).** A fake email or message (#11 phishing) — "your invoice is attached" — and the attachment or link installs the program when opened. No hole in the system needed; the user was persuaded to open the door. Or a fake download: a "free" tool, a cracked game, a poisoned search result.
2. **A hole in a program (a vulnerability).** Some program on the machine has a bug — an unpatched browser, an old Office, a weak web app. The attacker sends it crafted input (many earlier lessons are exactly this: #1, #5, #20…), the bug lets the attacker's code run, and that code installs the program. This is why patching matters: patching closes doors that need no human mistake at all.
3. **A program that was never clean (supply chain).** The user installs a real, wanted program — but it was poisoned at the source, or a fake copy of it. The bad part arrives *inside* something trusted.
4. **An insider.** A person with legitimate access installs it on purpose. No trick and no hole — the "attacker" was already allowed in.
5. **It spreads itself (a worm).** Some malware, once on one machine, copies itself to other machines on the network by itself. Then one tricked user can infect the whole office.

**So what *is* the bad program, once inside?** Your "mole" word is exactly right. It is a small, quiet program whose job is to *stay* and *listen*: it hides (starts with the machine, uses innocent-looking names), it waits, and it phones home for orders — "sleep, wake up, send me that file, delete this, spread there." In the trade it is called a RAT (remote access trojan) or simply an implant/beacon, and the phoning-home is called **command and control (C2)**. The tunneling of #37 is just one choice of telephone: instead of calling the attacker openly (easy to see and block), it whispers through DNS.

**The full picture, in one line:** *entry* (trick, hole, poisoned program, insider, worm) → *the mole settles in* → *it phones home for orders and leaks data out* — and #37 is only about that last step, the phone line. Stopping the phone line helps, but the real defence is at every step: patch the holes, train the humans, verify the programs, and watch what leaves.

---

## Follow-up — "the attacker must host a DNS server, right? A resolver?" (user asked)

Half right, and the half to fix is the word *resolver*. The attacker hosts a DNS server, yes — but the **authoritative server for his own domain**, not a resolver. The two jobs are different:

- A **resolver** is the ask-er: it takes a question from a computer and runs around the internet finding the answer. The victim already has one (the office's, or the ISP's, or 8.8.8.8).
- An **authoritative server** is the answer-er for one domain: it holds the final answers for `attacker.com` and everything under it.

**The setup, step by step:**
1. The attacker buys a normal domain, say `attacker.com` — cheap, no questions asked.
2. He tells the domain system: "the authoritative server for `attacker.com` is *my* server." (That is the domain's NS record — a public, ordinary setting every domain owner makes.)
3. He runs his own DNS server program on that machine. It does not behave like a normal one: when a question arrives, it does not look anything up — it *reads the question itself as the message*, saves the hidden piece, and builds its answer to carry the next order back.

**Now the delivery — and here is the beautiful, ugly part: the victim's own resolver does all the travelling.**
1. The mole asks its normal question: `stolen-piece-7.attacker.com` — to the office resolver, the only server it ever talks to.
2. The office resolver does its ordinary job: it has never heard of this name, so it walks the chain — asks the root, asks the `.com` servers, and they point it to the authoritative server for `attacker.com`… which is the attacker's machine.
3. The resolver delivers the question to the attacker's server, receives the "answer" (with orders hidden inside), and carries it back to the mole.

So the attacker never needs anyone to use *his* resolver. He only needs his server to be the official answer-er for his own domain — and the world's resolvers will bring him the messages for free, because delivering questions to the authoritative server is literally their job. That is why the mole's traffic looks so innocent: the infected computer only ever speaks to its own normal resolver.

**One line:** the attacker is not the postman; he owns the house at the end of the street, and the postman (the victim's resolver) delivers to him without knowing what is inside the envelopes.

---

## Follow-up — "aren't resolvers and DNS servers the same thing? Is 8.8.8.8 a resolver or a DNS server? How do they work together?" (user asked)

The confusion is natural because **"DNS server" is the umbrella word for all of them** — like "vehicle" covers both buses and trucks. Under that umbrella there are different jobs:

| Role | Job | Example |
|---|---|---|
| **Recursive resolver** | The detective. Takes your question, does all the legwork, returns the final answer | 8.8.8.8 (Google), 1.1.1.1 (Cloudflare), your ISP's, your office's |
| **Root servers** | The directory of directories. Know only one thing: who handles each ending (.com, .org, .in…) | 13 named root sets worldwide (many machines behind each) |
| **TLD servers** | Handle one ending. Know who is authoritative for each domain under it | the .com servers |
| **Authoritative servers** | The final answer-er for one domain. Hold that domain's actual records | the servers for `google.com`, or the attacker's server for `attacker.com` (#37) |

**So: 8.8.8.8 is a resolver** — Google Public DNS, a recursive resolver service. It holds almost no answers of its own (only a cache of recent ones). Its whole job is to go and *find* answers for you. When people say "change your DNS server to 8.8.8.8," they mean "use Google's resolver."

**One lookup, full journey — you type `www.example.com`:**
1. Your computer asks **its resolver** (say 8.8.8.8): "Where is `www.example.com`?" — and then waits. Your computer does no more work; the resolver owes it one final answer. (This one-question-one-final-answer pattern is why it is called *recursive*.)
2. The resolver checks its **cache** first — if it answered this recently, it replies instantly and the journey ends. Most queries end here.
3. Cache miss: the resolver asks a **root server**: "Who handles `.com`?" Root: "These TLD servers — ask them." (The root does not know `example.com` at all.)
4. The resolver asks a **.com TLD server**: "Who is authoritative for `example.com`?" TLD: "These servers — ask them."
5. The resolver asks `example.com`'s **authoritative server**: "Where is `www.example.com`?" It answers with the actual IP — it is the one place on earth whose answer is *the* truth for that name.
6. The resolver **caches** the answer (for as long as the record's TTL allows), and hands the IP back to your computer. Your browser now connects to that IP directly — DNS's job is done.

Notice the pattern: **each server knows only the next step down, except the authoritative server, which knows the answer, and the resolver, which does the whole walk on your behalf.** Steps 3–5, where the resolver asks question after question, are called *iterative* queries — the resolver is the only one who ever runs around; everyone else just answers the one question put to them.

**Why this matters for our lessons:** in #36, the resolver is the one whose cache gets poisoned — because everyone downstream trusts its answers. In #37, the attacker only had to own step 5 for his own domain, and the resolver's honest legwork delivered the tunnel's messages to him. One system, two different seats attacked.

**One line:** a resolver is a detective you hire; the root, TLD, and authoritative servers are the clerks he visits — and 8.8.8.8 is Google's detective agency, open to everyone.

---

## Memory Map — #37 DNS Tunneling (tiny)

```
#37 DNS TUNNELING — smuggling data inside the phone book
  every network must let DNS out (nothing works without
  lookups), so DNS is the last unblocked channel. tunneling
  hides a whole other conversation inside it: formally,
  every packet is "just DNS."

THE MECHANISM — data rides in the names
  UP (queries): the client CHOOSES the name to ask about.
    encode stolen data into the label:
    aGVsbG8td29ybGQ.attacker-example.com — the resolver
    chain forwards it to the authoritative server for that
    domain = the ATTACKER'S server, which logs + decodes.
    one slice of the file per question.
  DOWN (answers): attacker's server replies in TXT (or
    other) records carrying encoded commands/payloads.
  together = a full C2 channel (#104) + exfiltration pipe,
  out of a protocol the firewall waved through.

WHY IT WORKS
  DNS treated as plumbing, not content — nobody examined
    the names; a lookup channel with attacker-chosen
    names and attacker-written answers IS a data channel
  the RESOLVER delivers for you: infected host only talks
    to its own legit resolver, which couriers the query
    to the attacker's server (cf. #36: resolver as victim;
    here, as unwitting accomplice)
  bandwidth needs are tiny — keys, passwords, commands
    don't need megabits

ATTACKER'S COSTS: names ≤253 chars, answers small, a full
  round trip per slice, encoding overhead → kilobits, not
  megabits. fine for secrets, hopeless for bulk. and noisy
  in aggregate once anyone measures.

DETECTION (statistical, and strong)
  long high-entropy queried names (real names are words)
  huge counts of UNIQUE subdomains per domain/host (tunnel
    names never repeat — each carries new data; real ones
    repeat and cache)
  heavy TXT / exotic record types to one domain
  machine "resolved" 10,000 names and visited none of them

FIX
  force DNS through YOUR resolvers (block stray 53/853,
    govern DoH) — own the checkpoint the tunnel must cross
  DNS firewall/analytics at that checkpoint: entropy,
    volume, known-bad domains (read the mail, don't wave
    envelopes through)
  restrict exotic record types / answer sizes
  endpoint defence is the root: tunneling is malware
    ALREADY inside, phoning home — the voice, not the entry

THREAD: #36 corrupts DNS's ANSWERS to misdirect; #37
  abuses DNS's QUESTIONS to move data. same foundation —
  DNS built trusting and unexamined.
NEIGHBOURS: #36 DNS Poisoning · #38 Amplification (DNS as
            a weapon against others, at scale) · #104 C2
```
