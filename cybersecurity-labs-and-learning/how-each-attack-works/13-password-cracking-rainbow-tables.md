# Lesson 13 — Password Cracking / Rainbow Tables

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**The shift from #11/#12: the guessing goes OFFLINE**
Brute force (#11) guesses at the live login form — the server watches, rate-limits, locks accounts. Credential stuffing (#12) replays known pairs the same way. Password cracking removes the server from the game entirely:

```
1. Attacker steals the password DATABASE (via SQLi #1, a breach, an insider…)
   — it holds HASHES, not passwords:  alice → 5f4dcc3b5aa765d61d8327deb882cf99
2. Attacker takes the hashes HOME. No login form, no lockout, no logs,
   no rate limit. Their own GPUs, their own rules.
3. Guess a password → hash it → compare with the stolen hashes.
   Match = that was the password. Billions of guesses per second.
```

**Why hashes don't save you by themselves**
A hash function is one-way: you can't reverse `5f4dcc…` back into a password mathematically. But the attacker doesn't reverse anything — they **guess forward**. Hash the guess, compare. Passwords are human-chosen, so the guess order is devastatingly effective: dictionary words, names, leaked passwords from other breaches first (people reuse — #12 again), then mutations (`password` → `Password1` → `P@ssw0rd!`), then pure brute force by length. Against a fast hash, a modern GPU rig tests **billions of candidates per second** — every 8-character lowercase password falls in minutes; the human-memorable ones fall in seconds because they're tried first.

**Rainbow tables — precomputation, the time/space trade**
Why guess live at all? Precompute, once, the hashes of *every likely password* and store them as a lookup table:
```
password → hash     (computed once, stored)
stolen hash → look it up → password     (instant)
```
A pure lookup table for all passwords would be astronomically large, so rainbow tables compress it: store only the start and end of long **chains** — repeatedly hash, then "reduce" a hash back into a new candidate password, hash again, thousands of steps per chain. To crack: reduce the stolen hash through the same chain steps until you land on a stored chain-end, then rebuild that chain to find the exact password. The honest summary: **a rainbow table trades disk space and precompute time for cracking speed** — compute everything once, crack forever, near-instantly.

**The fix that kills rainbow tables: SALT**
Add a long, random, **unique-per-user** value to the password before hashing, and store the salt next to the hash (salts are not secret):
```
alice: salt A7f9… → hash(salt + her password)
bob:   salt Q3zz… → hash(salt + his password)   ← same password, DIFFERENT hash
```
Now a precomputed table is useless — it was built for *unsalted* passwords; every user's salt creates a different hash universe, so the attacker would need a fresh table **per user**, which costs more than just guessing. Salting also stops two users with the same password from showing the same hash. Note what salt does NOT do: it doesn't slow down guessing a *single* targeted account — it only defeats precomputation and cross-user shortcuts. That gap is closed by the next layer.

**The fix that slows guessing itself: a SLOW, costly hash**
Login hashing happens once per login — it can afford to take ~250ms and real memory. Guessing happens billions of times — that cost multiplies into impossibility. So password storage must use functions **designed to be expensive and tunable**:
- **Argon2id** — the current first choice (memory-hard: forces each guess to use lots of RAM, which is exactly what GPUs are short of per-core)
- **bcrypt** — the long-standing standard, with a cost factor you raise as hardware improves
- **scrypt** — memory-hard, older than Argon2
- **PBKDF2** — acceptable where compliance demands it (many iterations of a normal hash)

And the anti-pattern, still found in breached databases every year: a **fast general-purpose hash — MD5, SHA-1, even plain SHA-256 — is a password-storage bug.** Those functions were built to hash files at maximum speed; that speed is precisely what the cracker wants. If a breach reveals "passwords were stored as MD5," expect most of them public within days.

**Putting the whole password war together (#11–#13)**
```
#11 online guessing ... stopped by rate limits, lockouts, MFA
#12 stuffing .......... stopped by unique passwords + MFA + breach screening
#13 offline cracking .. blunted by SALT (kills tables) + SLOW HASH (kills speed)
                        + MFA (a cracked password alone still isn't enough)
                        + the breach not happening in the first place
```
Every layer assumes the one above it fails — the same containment thinking as the session and SSRF lessons. And it ends where the Passkeys note began: a system with **no shared secret at all** has no hash database worth stealing — which is why the industry is moving there.

Next is **#14 — OAuth Token Abuse**: when login is delegated to Google/Microsoft, the tokens that delegation produces become the new thing worth stealing. (The attack on MFA itself — Fatigue / Push Bombing — is #15.)

---

## Memory Map — #13 Password Cracking / Rainbow Tables (tiny)

```
#13 PASSWORD CRACKING — guessing goes OFFLINE
  setup: steal the hash DB → guess at HOME (own GPUs,
         no login form, no lockout, no logs, no rate limit)
  method: guess → hash it → compare. Never "reverse" the hash —
          passwords are human, so try leaked/common first,
          then mutations (P@ssw0rd!), then brute force by length
  speed: FAST hash (MD5/SHA-1/SHA-256) = billions/sec = bug

RAINBOW TABLES — precompute ONCE, look up forever
  store password→hash chains (hash→reduce→hash…), keep chain ends only
  trade: disk + precompute time  →  near-instant cracking

FIX 1 — SALT: random, unique PER USER, stored beside the hash (not secret)
        same password + different salt = different hash
        → tables useless (a fresh universe per user)
        → does NOT slow single-account guessing…
FIX 2 — SLOW HASH: …this does. Argon2id (memory-hard) · bcrypt ·
        scrypt · PBKDF2 — ~250ms is free for one login,
        fatal × billions of guesses
  + MFA: a cracked password alone still isn't enough

NEIGHBOURS: #11 guessing ONLINE (server watches) ·
            #12 known pairs replayed · #14 OAuth tokens ·
            #15 attacks MFA itself (fatigue/push bombing)
```

### Follow-up — "So we should go for a slow hash?" Yes — for passwords only

Yes, exactly — but scoped precisely: **slow hashing is for PASSWORD STORAGE, not for hashing in general.** The rule is about what the input is:

```
Input is a HUMAN PASSWORD (low entropy, guessable)
  → SLOW hash: Argon2id / bcrypt / scrypt / PBKDF2
  → because the attacker will guess it billions of times;
    every guess must be made to pay the full cost.

Input is HIGH-ENTROPY RANDOM data (session tokens, API keys,
reset tokens — long crypto-random strings from Lesson 10)
  → FAST hash (SHA-256) is correct for storing those.
  → there is nothing to guess: nobody brute-forces 128 random bits,
    so slowness buys nothing and only costs you.

Input is a FILE (integrity checks, checksums, dedup)
  → FAST hash, always — speed is the entire point there.
```

Why "slow" is affordable for you but fatal for the attacker — the asymmetry:
```
You:    1 hash per login        → 250 ms, the user never notices
Attacker: billions of hashes    → 250 ms × billions = centuries of GPU time
                                  (and Argon2id's memory hunger means a GPU
                                   can't run many guesses in parallel either)
```
Tuning notes:
- **Tune it, don't maximise it.** Target roughly 250–500 ms per verification on your own server hardware. Too slow creates a new problem: an attacker can flood your login endpoint and make your server burn expensive hashes — a CPU denial-of-service. Rate limiting on login (Lesson 11) is the companion control.
- **The cost factor is a dial, not a constant.** bcrypt's cost / Argon2's time+memory parameters are meant to be RAISED as hardware improves — re-check them yearly. Some systems transparently re-hash with stronger parameters at the user's next successful login.
- **Salt is still required** — slow and salted are separate defences (salt kills precomputation, slowness kills guessing speed); a slow hash without unique salts still lets one guess be tested against every user at once.

One line: *fast hashes protect data; slow hashes protect guesses — passwords are the thing attackers guess, so passwords get the slow one.*
