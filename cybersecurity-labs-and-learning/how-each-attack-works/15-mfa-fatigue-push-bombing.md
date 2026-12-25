# Lesson 15 — MFA Fatigue / Push Bombing

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**Where this sits: the attack on the safety net**
Lessons #11–#13 kept ending with the same fix: **MFA** — a guessed, stuffed, or cracked password alone is not enough. #15 is the attacker's answer. It steals nothing, guesses nothing, and breaks no cryptography. It attacks the one component every previous lesson assumed was solid: **the human holding the phone.**

**The setup the attacker needs first**
MFA fatigue is a *second-stage* attack. The attacker already has the victim's password — from stuffing (#12), a phish, a breach. They log in as the victim, correctly. The login stops at the MFA step and fires a push to the victim's phone: *"Approve sign-in?"* — and now the attacker has a problem they solve with psychology instead of technology.

**The attack: approve, approve, approve…**
```
2:00 AM — attacker's login attempt → push #1   victim: asleep / ignores
2:01 AM — attempt again           → push #2
2:02 AM — again                   → push #3
… 40, 60, 100 pushes …
        victim's phone buzzes nonstop. The victim now has a problem
        that ONE TAP solves: make it stop.
        → Approve.   Attacker is in.
```
Variants of the same pressure:
- **The helpful call:** mid-bombing, the attacker phones the victim posing as IT support — "we're testing the system, please approve the next prompt." The noise makes the story plausible.
- **The accidental tap:** push arrives exactly while the victim is unlocking their phone or tapping something else — a reflexive Approve.
- **The worn-down yes:** not malice, not carelessness — a tired person at 2 AM choosing silence. The attack converts *annoyance* into *authorisation*.

This is not theory: the 2022 Uber breach began exactly this way — a contractor, bombarded with pushes and then messaged by "IT" on WhatsApp, approved. Lapsus$ used the same play against several large companies. The common factor in every case: push MFA with a bare **Approve / Deny** button, which asks the user *"is this you?"* — a question a fatigued human will eventually answer wrong just to end the noise.

**Why plain push MFA is vulnerable by design**
A push approval proves only that *someone with the phone tapped yes*. It carries **no context binding**: the prompt doesn't prove the approver is the person who started the login, at that place, at that time. The attacker starts the login; the victim finishes it. Two different humans, one "successful" MFA. The factor is real — the *intent* behind the tap is what's forged, the same forgery shape as CSRF (#4) and consent phishing (#14): the system receives a genuine approval for an action the approver never meant.

**The fix — make the tap prove intent**

**1. Number matching — the direct counter.** The login screen shows a number ("Enter 47 in your app"); the push requires typing/selecting **that number** before approving. The attacker sees the number on *their* screen — the victim doesn't. A blind tap now proves nothing; approving requires information only the real login session has. This single change collapses the attack: bombing produces prompts the victim *cannot* complete for the attacker. Microsoft and others made it the default for exactly this reason.

**2. Context in the prompt.** Show *where and what*: "Approve sign-in to VPN from São Paulo, Brazil?" A victim in North Carolina, not signing in, now sees a lie instead of a nuisance — context turns a reflex into a decision.

**3. Rate-limit the pushes themselves.** Cap MFA challenges per account per hour; lock or step up after repeated *denied/ignored* prompts. A system that happily sends the 60th push in an hour is the weapon, not the bystander. (Same lesson as #11: unlimited attempts against a human fail the same way unlimited attempts against a password do.)

**4. Phishing-resistant MFA for the real fix.** Passkeys / FIDO2 security keys (the Passkeys concept from the Concepts & Books doc): the approval is a cryptographic signature bound to the real site's origin and the actual device — there is no "approve a stranger's login" button to fatigue, because the key simply won't sign a challenge it didn't originate from. Fatigue works on *decisions*; a key makes no decision to wear down.

**5. Detection and culture.** Alert on push storms (many prompts, no success, odd hours) as an incident, not a nuisance — and train the one rule that defeats the social half: **nobody from IT will ever ask you to approve a prompt you didn't start.** An unrequested push is always Deny + report.

**The deepest point:** every layer so far failed *upward* into this one. Passwords fell to guessing (#11), reuse (#12), and cracking (#13) — so we added a human check. The human check fell to *persistence against the human*. Security that terminates in "the user will do the right thing, the 60th time, at 2 AM" is security with a known breaking point. The mature fixes (number matching, context, FIDO2) all share one idea: **stop asking the human to judge, and make the approval carry proof** — information or cryptography the attacker doesn't have. That is the same thread as the whole course: don't trust a claim, verify a value.

Next is **#16 — NoSQL Injection**: back to the injection family from #1 — the same data-becomes-code disease, in a database that never spoke SQL.

---

## Memory Map — #15 MFA Fatigue / Push Bombing (tiny)

```
#15 MFA FATIGUE — attacking the HUMAN layer MFA added
  stage 2 attack: attacker ALREADY has the password (#11/#12/phish)
  → their login fires YOUR push prompt → they just need one YES

THE BOMBING
  push, push, push… 40–100 prompts, often at 2 AM
  variants: fake "IT support" call mid-bombing · reflexive tap
  victim taps Approve to MAKE IT STOP — annoyance → authorisation
  real cases: Uber 2022 (contractor + WhatsApp "IT"), Lapsus$

WHY PLAIN PUSH FAILS
  Approve/Deny proves "someone with the phone tapped" — NOT that
  the tapper started THIS login, here, now. No context binding.
  the approval is genuine; the INTENT is forged (cf. #4, #14)

FIX — make the tap PROVE INTENT
  NUMBER MATCHING: login screen shows 47, app demands 47 —
    attacker has the number, victim doesn't → blind taps die
  CONTEXT in prompt: app, location, device — a lie looks like a lie
  RATE-LIMIT pushes: cap challenges/hour; the 60th push is the weapon
  PASSKEYS / FIDO2 keys: origin-bound signature, no Approve button
    to fatigue — cryptography instead of a judgement call
  DETECT + CULTURE: push storm = incident; "IT will never ask you
    to approve a prompt you didn't start" → Deny + report

THREAD: passwords fell (#11–13) → added a human → human got worn
  down → stop asking the human to JUDGE; make approval carry PROOF
NEIGHBOURS: #12/#13 supply the password · #14 consent = same forgery
            of intent · #16 returns to injection (NoSQL)
```
