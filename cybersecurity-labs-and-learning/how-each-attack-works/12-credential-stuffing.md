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

## Memory Map — #12 Credential Stuffing (tiny)

```
#12 CREDENTIAL STUFFING — no guessing: REPLAY known breached pairs
  source: combo lists — billions of email:password pairs from OTHER breaches
  bet: the victim REUSED the same password on your site
  run: automation + botnets/residential proxies (each IP tries a few)
  math: 0.1–1% hit rate × billions of pairs = millions of accounts
  jackpot target: EMAIL — inbox control = password resets for everything
  tells: logins look LEGITIMATE (correct user + correct password) —
         the signal is volume + bot/proxy patterns, not failures
  THE BUG ISN'T IN YOUR SITE: your login works as designed —
         the flaw is password REUSE + other sites' breaches
  FIX: users — UNIQUE password per account (password manager), MFA
       sites — MFA · breached-pair screening (HIBP k-anonymity) ·
               bot/velocity detection · success-anomaly alerts
  NEIGHBOURS: #11 brute force/spraying = GUESSING online ·
              #13 cracking = OFFLINE against stolen hashes
```
