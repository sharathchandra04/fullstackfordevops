# Lesson 26 — Privilege Escalation: Vertical & Horizontal

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**The last identity lesson: using an account beyond its rights**
Every lesson in the identity block (#9–#15, #25) was about *becoming* someone — stealing, guessing, replaying, or fatiguing your way into an account. #26 assumes the attacker is **already legitimately logged in as themselves** — and asks the colder question: what can this low-privilege account reach that it was never granted? **Privilege escalation is the gap between the rights an account *has* and the rights it can *exercise*.** It comes in two directions, and naming them apart is the lesson:

**Horizontal escalation — same level, someone else's seat**
The attacker stays at their own privilege *tier* but crosses into **another user at the same tier**: a customer reading another customer's orders, invoices, medical records, private messages. If this sounds familiar, it should — it is exactly **IDOR from Lesson #3** (`/invoice/1042` → `/invoice/1043`), now named by its direction. Horizontal movement needs no admin powers at all; it just needs the app to check "is someone logged in?" instead of "**is this record theirs?**" The damage scales with the user base: one curious customer, everyone's data.

**Vertical escalation — a higher tier than you were given**
The attacker climbs **up** the privilege ladder: regular user → moderator → admin. The mechanisms are the course's greatest hits, aimed upward:
- **Forced browsing / missing checks:** the admin *page* is hidden from the menu, but the URL (`/admin/users`) works for anyone logged in — the UI hid it; the server never checked. (The purest form: authorisation enforced by *not showing the button*.)
- **Parameter tampering:** the request carries something the server trusts — `role=user` in a cookie, a hidden field, a JSON body (`{"role": "admin"}` in a profile-update call, #20's state-tamper shape) — and the attacker edits it. If the server reads the role from the *client's* copy instead of its own records, the client just promoted themselves.
- **Function-level gaps:** ordinary users can't *see* the "delete user" or "issue refund" function — but the API endpoint behind it never verifies the caller's role, so a direct call works. The check existed in the interface, not in the function.
- **Token/claim forgery variants:** a JWT whose role claim is trusted without signature verification (or with a weak/guessed key — #14's validation failures, cashed in as a promotion).

**Why it happens — authentication checked once, authorisation checked nowhere**
The recurring root, stated in #3 and now generalised: apps carefully verify **who you are** (authentication) at login, then lazily assume that a logged-in user will only do what the UI offers them (**authorisation** — what you may do — checked per screen at best, per request at worst never). But the attacker doesn't use the UI; they use requests. Every endpoint is a door, and authorisation has to be a lock **on the door itself** — server-side, on every request, against the server's own record of the caller's rights — not a curtain in front of it.

**The blast radius difference (why vertical is feared more)**
Horizontal = one tier's data, *wide*: potentially every user's records, but still within the app's ordinary powers. Vertical = the app's *control plane*: user management, configuration, data export, sometimes the path onward to the system-level escalation of Priority 3 (#64 SUID, #69 kernel — same word, bigger stage: there, a logged-in *system* user climbs to root; here, an app user climbs to admin). In real breaches the two chain: horizontal access finds an admin's data or a weak account, vertical converts it into ownership.

**The fix — #3's fix, stated as a system**
1. **Server-side authorisation on every request:** for each action, check (a) does this *role* permit it (vertical), and (b) does this *object* belong to / is it visible to this user (horizontal). Both, every time, from the server's own data — never from client-supplied role claims, cookies, or hidden fields.
2. **Deny by default:** endpoints are closed unless a rule explicitly opens them to the caller's role; new features ship locked, not open.
3. **Roles live server-side:** the role used for decisions comes from the server's session/record. A JWT's claims are only as good as their *verified signature* plus a server that treats even verified claims as a cache, not gospel, for sensitive actions.
4. **Test both directions:** automated checks that user A cannot read user B's objects (horizontal) and cannot call admin functions (vertical) — because these bugs are invisible in normal use: the app *works fine* for everyone doing what they're supposed to.
5. **Log privilege-shaped events:** role changes, admin-function calls, cross-user access denials spiking — escalation attempts are quiet in the UI and loud in the logs, if the logs exist.

**Course thread:** the identity block opened with becoming someone else (#9) and closes with *outgrowing who you legitimately are*. Notice the fix never changed since #3: **the server must check, on every request, with its own records.** #26 is #3 grown up — same missing check, both directions, whole application.

Next is **#27 — Replay Attack [Cryptography]**: #25's protocol-level twin — replay aimed not at credentials but at *messages and transactions*, and the freshness machinery (nonces, timestamps, sequence numbers) that cryptography builds against it.

---

## Memory Map — #26 Privilege Escalation (tiny)

```
#26 PRIVILEGE ESCALATION — rights exercised > rights granted
  attacker is ALREADY logged in, legitimately, as themselves.
  authentication (who you are) was fine; AUTHORISATION (what you
  may do) is what's missing. Two directions:

HORIZONTAL — same tier, someone else's seat
  customer A reads customer B's orders/invoices/records
  = IDOR (#3) named by direction: app checked "logged in?"
  instead of "is this record THEIRS?" Damage scales with user base.

VERTICAL — climb a tier: user → moderator → admin
  forced browsing: /admin/users works, it was only hidden in the UI
  parameter tampering: role=user → admin in cookie/hidden field/
    JSON body — server trusted the CLIENT's copy of the role
  function gaps: endpoint behind "delete user" never checks role
  token claims: JWT role trusted without real signature checks (#14)

WHY: login checks identity ONCE; nothing checks rights per request.
  the attacker doesn't use the UI — they use REQUESTS. Every
  endpoint is a door; a hidden button is a curtain, not a lock.

BLAST: horizontal = one tier's data, WIDE (everyone's records)
       vertical = the CONTROL PLANE (users, config, exports) —
       and the on-ramp to system-level escalation (Priority 3)

FIX (= #3 as a system)
  server-side check on EVERY request, both questions:
    (a) does this ROLE permit it? (b) is this OBJECT theirs?
  deny by default · roles from the SERVER's records, never from
    client-supplied claims/cookies/fields
  test BOTH directions automatically — the app "works fine"
    for honest users, so these bugs hide until attacked
  log role changes + admin calls + denial spikes

THREAD: identity block opened at BECOMING someone (#9) and closes
  at OUTGROWING who you are. The fix never changed since #3.
NEIGHBOURS: #3 IDOR (horizontal's first form) · #14 (forged claims)
            Priority 3 #64/#69 = same climb on the OS stage
```
