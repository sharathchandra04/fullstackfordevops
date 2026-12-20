# Lesson 12 — Credential Stuffing

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**What it is**
Brute force (#11) *guesses* passwords. Credential stuffing doesn't guess anything — it **replays known username + password pairs stolen from other breaches** against a site the victim also uses, betting the victim reused the same password.

```
Breach at some forum      →  2 billion email/password pairs leak
Attacker's "combo list"   →  user@gmail.com : Sunshine99
Test that pair, automatically, against:
    Gmail?  a bank?  Amazon?  the company VPN?  …
Wherever the user reused Sunshine99 → the attacker walks in
                           with the CORRECT password, first try.
```

**Why it works — the one human habit it feeds on**
People reuse passwords across sites because remembering 80 unique ones is impossible unaided. Surveys consistently find a majority reuse some or all passwords. So a breach at a low-value site (a forum with weak security) becomes a key to high-value accounts (email, banking) that were never breached themselves. **Your account's security now depends on the worst site you ever reused its password on.** Email accounts are the jackpot target: control the inbox and password resets for everything else follow.

**How it's run — industrialised, not manual**
- **Combo lists:** billions of pairs circulate, merged from many breaches, cleaned and sold/shared.
- **Automation tools** load the list plus a target site's login format, and test pairs at scale — checking each account, logging the hits ("valids"), often also pulling balances/loyalty points/account details for resale.
- **Botnets and residential proxies** spread the attempts across thousands of real-looking home IPs, so per-IP rate limits and blocklists barely bite — each source tries only a handful of accounts, like spraying's patience applied to infrastructure.
- **Success rate is tiny and irrelevant:** even 0.1–1% of a billion pairs is millions of accounts. The economics work *because* the list is nearly free and the testing is automated.

**Vs the neighbours — keep the three apart**
```
Brute force (#11):   many GUESSED passwords → one account
Password spraying:   few COMMON passwords → many accounts
Credential stuffing: KNOWN pairs from breaches → wherever they were reused
```
Stuffing attempts look like *legitimate* logins — correct username, correct password, plausible client — which is why they're harder to spot than a flood of failures. The failure rate per account is low; the aggregate volume and the bot/proxy patterns are the tell.

**The fix — from both sides of the login form**

*For the user (the real root fix):*
- **A unique password for every account** — which in practice means **a password manager** generating and remembering them. One breach then compromises exactly one account.
- **MFA everywhere it matters** — a stuffed pair alone no longer gets in.

*For the site (assume your users' passwords have leaked somewhere):*
- **MFA** — same point, site's side: it's the layer that makes a correct password insufficient.
- **Breached-password screening:** check login attempts and new passwords against known-breached pair/password lists (services like Have I Been Pwned expose this safely via k-anonymity — the full password never leaves your server). A login with the *correct* password that also appears in a breach pair for that email is a stuffing hit until proven otherwise: step up, challenge, force a reset.
- **Bot and velocity detection:** thousands of logins from proxies/botnets have fingerprints — impossible device mixes, headless-browser traits, inhuman timing, one IP touching many accounts. This is an arms race, but it raises the cost from "free" to "effort."
- **Rate limiting + alerting on login success anomalies** — a sudden rise in successful logins from new devices/geographies is the stuffing wave arriving.
- CAPTCHA on login helps but is a speed bump, not a wall (solving services exist) — a supporting layer only, like the Referer check in Lesson 4.

**The deepest point:** every previous lesson was a flaw in *the site's code or config*. Credential stuffing exploits no bug in your site at all — your login works exactly as designed. The vulnerability lives in the *ecosystem*: other sites' breaches plus human password reuse. That's why its fixes are ecosystem-shaped too (managers, MFA, breach screening) rather than a patch. You cannot code your way out of your users' passwords being known — you can only make a known password not enough.

Next is **#13 — Password Cracking / Rainbow Tables**: when the attacker stops asking the login form entirely and steals the hash database to guess *offline*.

---

## Memory Map — the whole course so far (#1–#12), tiny

```
ROOT IDEA: a trusted boundary is crossed — data, requests, files,
           tokens, or passwords are trusted when they shouldn't be.

INJECTION — data becomes CODE (fix: separate code from data)
  #1 SQLi ............ data→SQL in DB ......... prepared statements
  #2 XSS ............. data→JS in browser ..... output encoding, HttpOnly, CSP
  #5 Command Inj ..... data→shell command ..... arg list, shell=False, allowlist

MISSING CHECK — code fine, question never asked
  #3 IDOR ............ change the ID .......... server-side ownership check
                                                (UUID = obscurity, not a fix)

FORGERY — a trusted party is made to act
  #4 CSRF ............ borrows victim's BROWSER (cookie rides along)
                       → anti-CSRF token, SameSite, no state change on GET
  #8 SSRF ............ borrows server's NETWORK POSITION
                       → allowlist + check RESOLVED IP, IMDSv2, egress proxy
                       bypasses: DNS rebinding (TOCTOU), redirects, URL parsing

FILES — user input becomes a PATH
  #6 Traversal ....... ../ READ any file ...... ID→file map, canonicalise+prefix check
  #7 Inclusion ....... INCLUDE = RUN the file . key→fixed file, allow_url_include Off
                       (LFI escalation: log poisoning)

SESSION — the ID/token IS the identity (bearer: who presents it, is it)
  #9 Fixation ........ attacker PLANTS the ID pre-login → regenerate ID at login
  #10 Theft .......... token taken AFTER: sniffing / XSS-read / guessing /
                       URL+logs+Referer leaks / malware
                       → Secure+HttpOnly, crypto-random, NEVER in URL,
                         short life + server-side revocation
                       Referer = "I came from <full URL>" header
                       Referrer-Policy = site-set, per HTML document
                         (SPA: one document = one header is enough)

PASSWORDS — attacking the login itself, ONLINE
  #11 Brute force .... many guesses → 1 account .. lockout/rate-limit (careful: DoS)
      Spraying ....... few common → MANY accounts (walks under lockout)
  #12 Stuffing ....... KNOWN breached pairs → password REUSE is the bug
  fix for all three: MFA (a correct password stops being enough),
                     breached-password screening, unique passwords via manager

THREAD THROUGH ALL OF IT:
  user supplies a VALUE, never the STRUCTURE ·
  server must own the critical value ·
  check the thing actually used, at the moment it's used ·
  every fix is a layer — containment assumes the layer above fails.
```
