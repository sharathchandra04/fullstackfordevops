# Lesson 9 — Session Fixation / Session Hijacking

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**First, the thing being attacked — the session ID**

HTTP forgets you between requests. So after you log in, the server gives your browser a **session ID** — a long random string in a cookie — and from then on your browser presents it with every request instead of your password:
```
Cookie: session=9f3ka81hd...
```
The server looks the ID up in its session store, finds "this is Sharath, logged in," and serves you. Critical property: **the session ID is a bearer token — whoever presents it *is* the user, as far as the server knows.** It never asks for the password again. So every session attack is really one question: *how does the attacker end up presenting your session ID?* Fixation and hijacking are the two families of answers.

**Session Fixation — the attacker chooses the ID in advance**

This is the subtle one: nothing is stolen. The attacker *plants* an ID and waits for the victim to make it valuable.

1. **Attacker obtains a valid session ID** — they just visit the target site, and the site issues them one, say `session=AAAA`, before any login. (Some broken sites even accept an ID the visitor simply invents.)
2. **Attacker plants that ID in the victim's browser.** Classic routes: a link like `http://bank.example/login?session=AAAA` if the site accepts session IDs from the URL, or setting a cookie for the victim from a related subdomain the attacker controls.
3. **Victim logs in — with session `AAAA`.** Here is the actual bug: the site authenticates the victim but **keeps the same session ID** it had before login. The ID didn't change; what it *means* did — `AAAA` is now "logged in as the victim."
4. **Attacker presents `AAAA`** — which they knew all along — and the server greets them as the victim. Full account access, and the attacker never saw the victim's password, never intercepted anything, never stole a token. They *pre-positioned* one.

Memory hook: **fixation = the attacker picks the lock in advance, then waits for the victim to put their valuables behind it.**

**Session Hijacking — taking over a session that already exists**

The general term for ending up with someone's *live* session ID by any means: sniffing it off an unencrypted connection, reading it with XSS (`document.cookie` — Lesson 2's stored payload did exactly this), finding it in a URL that leaked into logs or a `Referer` header, malware on the device, and so on. The *theft channels* are Lesson #10's whole subject; this lesson's point is the shared consequence: once presented, a stolen ID works until it expires or is invalidated, because the server can't distinguish the real browser from any other presenter of the same string.

Fixation vs hijacking, one line each:
- **Fixation:** attacker *sets* the ID **before** login, victim unknowingly upgrades it.
- **Hijacking:** attacker *gets* the ID **after** login, from a session already worth having.

**The fix**

**1. Regenerate the session ID at login — the fixation killer.** The moment authentication succeeds (and at any privilege change, e.g. becoming admin, checking out), the server must throw away the old ID and issue a **brand-new** one:
```
Before login:  session=AAAA      (anonymous, worthless)
Login succeeds → server destroys AAAA, issues session=ZZ99
After login:   session=ZZ99      (the only ID that means "logged in")
```
Now the attacker's planted `AAAA` is a dead string the instant the victim logs in. This single rule — *never let a pre-authentication ID survive authentication* — ends fixation completely. It's the session version of a pattern you know: the dangerous moment is a **transition** (anonymous → authenticated), and state from before the transition must not carry across it.

**2. Only accept session IDs the server itself issued, and only via cookie.** Never accept them from URLs or POST bodies — that acceptance is what let the attacker plant one. An ID the server has no record of creating is rejected, not adopted.

**3. Protect the ID in transit and at rest in the browser** (this is also #10's ground): cookie flags `Secure` (HTTPS only, so it can't be sniffed off a plain-HTTP request), `HttpOnly` (JavaScript can't read it, blunting XSS theft), `SameSite` (limits cross-site sending, Lesson 4).

**4. Give sessions a life and a death:** idle timeout, absolute lifetime cap, and **invalidate on logout** server-side — deleting the cookie in the browser is not enough if the server still honours the ID. Short, expiring, revocable IDs shrink the window in which any stolen or fixed ID is worth anything.

Notice how this lesson connects backwards: XSS (#2) is a *delivery mechanism* for hijacking, CSRF (#4) is what a hijacked-or-not session cookie enables, and the fixation fix is the same instinct as prepared statements — **the server must own the critical value.** The moment the server lets an outsider choose or supply the token that represents identity, identity is compromised.

Next is **#10 — Session Token Theft**: the catalogue of ways a live session ID (or token) gets taken — sniffing, XSS, logs, referers, predictable IDs — and how each is closed.

---

## Memory Map — #9 Session Fixation / Hijacking (tiny)

```
#9 — the SESSION ID is a bearer token: who presents it, IS the user
  FIXATION: attacker PLANTS an ID before login (link with ?sid=…) ·
            victim logs in → the planted ID becomes authenticated ·
            attacker already knows it → walks in
  HIJACKING: taking over an ID that's ALREADY live (theft = #10)
  FIX: REGENERATE the ID at login and at every privilege change ·
       server-issued IDs ONLY, in cookies (never accepted from URLs) ·
       Secure + HttpOnly + SameSite · idle/absolute timeouts ·
       server-side invalidation at logout
  one line: never let an ID the attacker chose survive the login
```
