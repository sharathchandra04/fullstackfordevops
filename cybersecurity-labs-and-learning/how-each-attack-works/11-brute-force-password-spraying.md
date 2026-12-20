# Lesson 11 — Brute Force / Password Spraying

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**What it is**
No cleverness, no injection, no stolen token. The attacker simply **guesses passwords at the login form, at machine speed and scale** — and wins because some passwords are guessable and many login forms let you guess forever. It's an attack on arithmetic: how many tries do I get, and how weak is the secret?

It comes in two shapes, and the difference between them is the whole lesson:

**Shape 1 — Brute Force: many passwords, one account**
```
Target: admin@company.example
Try:    password, password1, Password123, admin2024, qwerty,
        letmein, Company2024!, … (thousands to millions of candidates)
```
One victim, a flood of guesses. Loud and simple — and it's the shape every basic defence is built to stop: after N failures, lock the account or slow down. Which is exactly why attackers mostly moved to shape 2.

**Shape 2 — Password Spraying: few passwords, many accounts**
Flip the axes:
```
Passwords: just 3 — Password123, Welcome2024!, Company123
Targets:   EVERY account — 5,000 employees' emails, gathered
           from LinkedIn, the company site, earlier breaches
Round:     try Password123 against all 5,000 → wait an hour →
           try Welcome2024! against all 5,000 → …
```
Each individual account sees only **one failed login per hour** — far below any lockout threshold. No account ever gets locked, no alarm trips on a single user. But across 5,000 accounts, the law of averages does the work: if even 1% of people picked one of the world's most common passwords, that's ~50 accounts from 3 guesses each. Spraying is brute force **rotated 90 degrees to walk under the lockout radar**.

Why the candidate passwords work so reliably: people pick passwords that are memorable and policy-shaped — a capitalised word, digits, a `!`, often the season, the year, or **the company's own name** (`Company2024!` passes most complexity rules and is sprayed constantly). Complexity rules force *format*, not *unpredictability* — a crucial distinction that returns in Lesson 13 (Password Cracking).

**How you'd spot it (defender's view)**
- Brute force: one account, thousands of failures — trivial to see, if anyone is looking.
- Spraying: thousands of accounts, one or two failures *each*, often from one or a few source IPs, failures spread evenly like clockwork, and a success rate slightly above zero. The signal is in the **aggregate**, never in a single account's log — which is why per-account lockouts miss it entirely and centralised login monitoring exists.

**The fix — layers, because each has a known weakness**

**1. MFA — the layer that actually ends the game.** A guessed password alone no longer logs anyone in; the attacker also needs the victim's phone/authenticator. Every defence below *reduces* guessing; MFA makes a correct guess insufficient. If you remember one fix from this lesson, it's this one.

**2. Rate limiting — by account AND by source.** Slow down repeated failures per account, and separately per IP/device, so both shapes get expensive. Spraying's counter is the source-side view: one IP failing against 300 different accounts in an hour is itself the alarm, regardless of per-account counts.

**3. Account lockout — useful, but handle with care.** Locking after N failures stops shape 1, but creates a new weapon: anyone can lock *anyone else's* account just by failing N logins with their email — a trivial denial-of-service against, say, the CEO before a big meeting. That's why many systems prefer progressive delays and CAPTCHA challenges over hard lockouts, or lock the *source* rather than the account. A defence that hands the attacker a new attack is a trade-off, not a solution.

**4. Reject known-bad passwords at signup/change.** Screen new passwords against lists of breached and commonly used passwords (`Password123` should simply be refused: "this password appears in known breaches"). This attacks the supply side of spraying — if nobody *can* choose a top-1000 password, the spray has nothing to hit. NIST's current guidance backs exactly this, over forced complexity rituals.

**5. Monitoring and alerting** on the aggregate patterns above — many-accounts-failing is a pageable event, not log noise.

**Where this sits in the course:** #11 guesses passwords *online*, against the live login form, limited by whatever the server allows — that's why patience and spraying matter. #12 Credential Stuffing industrialises it with *already-known* username/password pairs from other breaches. And #13 Password Cracking moves *offline*: steal the hash database, and guess billions of times per second on your own hardware with no server watching at all. Same war over password guessability, three very different battlefields.

Next is **#12 — Credential Stuffing**: why a password you reused is a key to accounts the attacker has never touched.

---

## Memory Map — #11 Brute Force / Password Spraying (tiny)

```
#11 — GUESSING passwords at the LIVE login form (online)
      question it asks: how many tries do I get, how weak is the secret?

TWO SHAPES — same attack, axes flipped
  BRUTE FORCE ... MANY passwords → ONE account
                  loud · the shape lockouts were built to stop
  SPRAYING ...... FEW passwords → MANY accounts
                  1 failure/account/hour = under every lockout threshold
                  ~1% of 5,000 accounts use a top password = ~50 wins

WHY THE GUESSES WORK
  candidates: password · Password123 · Welcome2024! · <Company>2024!
  complexity rules force FORMAT, not unpredictability

DETECTION
  brute force: one account, thousands of failures — obvious
  spraying:    signal is in the AGGREGATE, never one account's log
               (many accounts × 1–2 failures, clockwork timing, one/few IPs)

THE LOCKOUT PARADOX
  lock after N failures stops brute force —
  but hands anyone a DoS: fail N logins as the CEO, lock the CEO out

FIX — layers
  MFA ............... the one that ENDS it: correct guess no longer enough
  RATE LIMIT ........ per ACCOUNT and per SOURCE (source view catches spraying)
  REJECT KNOWN-BAD ... screen new passwords against breached/common lists
                       (NIST: blocklist > complexity rituals)
  MONITOR ........... many-accounts-failing = an alarm, not log noise

NEIGHBOURS: #12 stuffing = KNOWN pairs, no guessing ·
            #13 cracking = OFFLINE, stolen hashes, no server watching
```
