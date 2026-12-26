# Lesson 28 — Weak RNG [Cryptography]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**Everything you have built so far stands on this**
Look back at what the fixes were *made of*: session IDs (#9 — long random tokens), `state` and `code_verifier` (#14), nonces and challenges (#27), password-reset tokens (#10), salts (#13), encryption keys, IVs. Every one of them is a **random number**, and every defence assumed the same thing: *the attacker cannot guess the next one.* Weak RNG is the lesson where that assumption itself is the vulnerability. If the "random" values are predictable, the attacker doesn't attack the protocol at all — they **compute the future tokens** and simply arrive holding them.

**Two kinds of "random" — the whole distinction**
- **Ordinary PRNGs** (Python's `random`, Java's `java.util.Random`, C's `rand()`, `Math.random()`): built for *simulation and games* — fast, statistically pretty, and **completely deterministic**: the entire future sequence is fixed by one starting value, the **seed**. See enough outputs (sometimes just one or two), and you can reconstruct the seed and predict everything after — and everything *before*.
- **CSPRNGs** (cryptographically secure): `secrets` / `os.urandom` (Python), `SecureRandom` (Java), `crypto.getRandomValues` (browsers), seeded from operating-system **entropy** (hardware noise, timing jitter). Designed so that outputs reveal nothing usable about past or future values, and the seed can never be practically guessed because it carries real unpredictability — **entropy** — in large quantity.

Using the first kind for a security value is the classic form of this bug: the code *looks* identical (`generate_random_token()`), and the difference only exists in whether the future is computable.

**The other failure shapes (not just the wrong function)**
1. **Low-entropy seeds:** a strong algorithm seeded from the *current time* (guessable to the second — try every seed in the plausible minute and match the observed token), the process ID, or a short counter. The space of possible seeds is small enough to brute force — this is #11's guessing attack aimed at the seed instead of the password.
2. **Too few bits:** a 32-bit token has ~4 billion possibilities — a lot to a human, an afternoon to a script, and birthday collisions arrive far sooner than intuition says.
3. **Predictable constructions:** tokens built from timestamps, usernames, incrementing IDs, or hashes of guessable inputs (`md5(username + time)`) — no RNG involved at all, just the *appearance* of randomness (a long hex string is not automatically unpredictable — #13's hashes of guessable things are guessable).
4. **Broken real-world cases to recognise:** the 2008 Debian OpenSSL disaster (a code change accidentally reduced the seed space to roughly the process ID — ~32,767 possible keys — so every key generated on Debian/Ubuntu for two years was enumerable); early Netscape SSL seeded from time + PIDs and was predicted by researchers within a year of launch; countless password-reset-token CVEs that are this lesson with a product name attached.

**What prediction buys the attacker — the course, replayed against you**
- **Session IDs** predicted → hijacking without theft (#9/#10 with the stealing step deleted).
- **Password-reset tokens** predicted → request a reset for *your own* account, learn the generator's state, compute the token issued for the *victim's* reset, use it first.
- **Nonces/challenges** predicted → #27's freshness machinery pre-defeated: the attacker knows tomorrow's challenge today.
- **Keys/IVs** predicted or colliding → encryption that can be decrypted, or (with repeated IVs) patterns that leak plaintext.
Notice: none of these attacks touch the *protocol*. The protocol can be perfect; if its dice are loaded, every guarantee built on the dice falls together. RNG is load-bearing infrastructure.

**The fix**
1. **Use a CSPRNG for anything security-shaped** — tokens, IDs, salts, nonces, keys, reset links, OTPs. Language rule of thumb: if the function is named `random` without `secure`/`crypto`/`secrets` in it, it is the wrong function.
2. **Enough bits:** 128 bits minimum for tokens/IDs (the course's "long random token" from #10, quantified) — at that size, guessing is not a practical strategy even at nation-state scale.
3. **Let the OS seed it** — never seed from time, PID, username, or a counter; never write your own generator. Entropy collection is the operating system's job and it is good at it.
4. **Never construct tokens from guessable ingredients** (hashes of usernames/timestamps/IDs). If a value must be unpredictable, *generate* it randomly and store the mapping server-side — the #9 pattern again.
5. **Audit the quiet places:** reset tokens, API keys, invitation links, CSRF tokens (#4), JWT IDs — RNG bugs hide in the values nobody thought of as "keys," which is most of the values on this list.

**Thread:** Priority 1 ended by questioning its own foundations. #27's freshness is made of random numbers; #28 says the numbers must deserve the trust. When a system claims "unguessable," the only question that matters is: *generated how, from how much entropy?*

Next is **#29 — Race Condition / TOCTOU [Software & Memory]** — filed under Software & Memory in the pack, but in substance a timing/logic attack: the check passes, the world changes, then the use happens. (Decision pending from the user on whether to cover it or skip with the memory block.)

---

## Follow-up — the two landmark cases, explained (user asked)

**Case 1 — Debian OpenSSL, 2006–2008: the seed shrank to one small number**

Background: OpenSSL is the cryptography library inside a huge share of the world's servers, and generating a key starts by *seeding* its random generator with entropy. In 2006 a Debian maintainer was chasing warnings from a code-analysis tool (Valgrind), which complained that OpenSSL read *uninitialised memory* — deliberately, as one of its entropy sources. To silence the warnings, he commented out the lines that mixed that memory into the seed. The change looked harmless — it removed "junk" — but those lines were feeding most of the unpredictability. What survived as effective seed material was essentially just the **process ID (PID)**: the small number the operating system gives each running program.

How small is that space? Linux PIDs of that era ran only up to **32,767**. So instead of a key drawn from an astronomically large space, every key generated on Debian and Ubuntu for roughly **two years** (September 2006 – May 2008) was one of at most ~32,767 possibilities per key type and size. Attackers pre-generated **the entire universe of possible keys** — downloadable keyring files circulated — and testing a victim's key against the list (or just trying them) became trivial. SSH keys, TLS certificates, VPN keys: all quietly enumerable, and nothing about any individual key *looked* wrong — it was a proper-length, proper-format key, chosen from a thimble.

The lessons inside the lesson: (a) the failure was a **two-line maintenance edit** by someone acting in good faith, not an attack; (b) "the code change silenced a warning" passed review because almost nobody understood that the "junk" was load-bearing entropy — which is why #28's fix says *never touch the generator yourself*; (c) disclosure in May 2008 forced mass key regeneration and blacklists of the known-weak keys — the cleanup had to assume two years of keys were public property.

**Case 2 — Netscape SSL, 1995: seeded from things an attacker can know**

Netscape's browser created the key material for early SSL connections with a home-grown generator seeded from three values: the **time of day** (seconds and microseconds), the browser's **process ID**, and its **parent process ID**. In 1995 two Berkeley graduate students (Ian Goldberg and David Wagner) examined it and pointed out that all three ingredients are *knowable or narrowable*: the time is roughly when the connection visibly happens, and PIDs are small numbers in a limited range. Feed the plausible combinations through the same generator and one of them reproduces the victim's exact key material — they reported recovering it in well under a minute of computing (about 25 seconds in their account). The encryption itself (RC4/40-bit export-grade at the time) was a separate weakness; their point was the *seed* made even the session's secrecy a guessing game over a tiny space.

The pattern both cases share — and why they are the same lesson: **nobody broke the cipher, and nobody guessed a long key.** In each, the *output* was full-length and looked random; the *input space* was tiny. Security lived in the size of the space the secret was actually drawn from, not in the length of the value printed out. That is the sentence #28's Memory Map compresses: *unguessable is a claim about generation, not length.* The password-reset-token CVEs are this same shape at application scale: a reset token printed as an impressive 32-character hex string, but generated from time + user ID — so the real space is "every second in the last hour × one known ID," and the attacker regenerates the token instead of guessing the string.

---

## Memory Map — #28 Weak RNG (tiny)

```
#28 WEAK RNG — the dice are loaded; every fix built on them falls
  session IDs (#9) · state/verifier (#14) · nonces (#27) · reset
  tokens (#10) · salts (#13) · keys/IVs — ALL are random numbers.
  every defence assumed: "the attacker can't guess the next one."

TWO KINDS OF "RANDOM"
  PRNG (random, java.util.Random, rand(), Math.random): built for
    games/simulations. DETERMINISTIC — one seed fixes the whole
    sequence; observe outputs → reconstruct seed → predict all
    future AND past values.
  CSPRNG (secrets, SecureRandom, os.urandom, getRandomValues):
    seeded from OS ENTROPY; outputs reveal nothing about any
    other value. This is the only kind allowed near security.

FAILURE SHAPES
  wrong function: PRNG used for a token — code looks identical
  low-entropy seed: time / PID / counter → brute-force the seed
    space (#11's guessing, aimed at the seed)
  too few bits: 32-bit token = an afternoon of scripting
  fake randomness: md5(username + time) — a hash of guessable
    inputs is guessable (#13); long hex ≠ unpredictable
  landmarks: Debian OpenSSL 2008 (seed ≈ PID → ~32k possible keys,
    two years of enumerable keys) · early Netscape SSL (time+PID)

PREDICTION BUYS: sessions without theft (#9/#10) · reset tokens
  computed before use · nonces known in advance (#27 pre-defeated)
  · keys/IVs that decrypt or leak. The protocol stays perfect —
  and falls anyway, because its dice were loaded.

FIX
  CSPRNG for anything security-shaped: if it doesn't say
    secure/crypto/secrets, it's the wrong function
  ≥128 bits for tokens/IDs (quantifies #10's "long random token")
  OS seeds it — never time/PID/username/counter, never hand-rolled
  never build tokens from guessable ingredients; generate randomly,
    store the mapping server-side (#9's pattern)
  audit the quiet values: resets, API keys, invites, CSRF tokens

THREAD: "unguessable" is a claim about GENERATION, not length.
  Ask of every token: generated how, from how much entropy?
NEIGHBOURS: #27 (freshness = random numbers) · #29 Race Condition
            [Software & Memory — timing/logic in substance]
```
