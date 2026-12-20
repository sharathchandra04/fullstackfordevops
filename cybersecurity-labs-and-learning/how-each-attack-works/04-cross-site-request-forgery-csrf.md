# Lesson 4 — Cross-Site Request Forgery (CSRF)

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**What it is**
The attacker doesn't steal your login or inject code. They **borrow your browser**.

You're logged into your bank. Your browser holds a session cookie, and it sends that cookie **automatically** with every request to the bank — no matter which site triggered the request. CSRF exploits exactly that: a malicious site makes *your* browser send a request to the bank, and the bank sees your cookie and treats it as your action.

You never clicked anything on the bank's site. You just visited the wrong page while logged in.

**How people do it**

Your bank's transfer form normally sends:
```
POST /transfer   to=alice&amount=100      Cookie: session=YOURS
```

Attacker's page, which you visit in another tab, contains this:
```html
<form action="https://bank.example/transfer" method="POST" id="f">
  <input type="hidden" name="to" value="attacker">
  <input type="hidden" name="amount" value="5000">
</form>
<script>document.getElementById('f').submit()</script>
```

Page loads → form auto-submits → **your browser** sends the POST to the bank **with your session cookie attached** → bank executes a $5000 transfer to the attacker. From the bank's logs, it's indistinguishable from you doing it.

The GET version is even simpler — if a site (wrongly) changes state on a GET, one image tag is enough:
```html
<img src="https://bank.example/transfer?to=attacker&amount=5000">
```
Browser loads the "image" → sends the request with cookies → transfer happens. The image is broken; the damage is done.

Common real targets: change the account email (then reset the password), change password directly, add an admin user, transfer funds, place an order.

**Three conditions — all must hold**
1. You're **logged in** to the target site with cookie-based authentication.
2. The action is **predictable** — the attacker knows the URL and all parameters in advance, nothing secret is required.
3. The site **doesn't verify the request really came from its own pages**.

Remove any one and CSRF fails.

**What the attacker can't do**
Read the response. The same-origin policy blocks their page from *seeing* what the bank returned. They don't need to — they fire blind and check their own bank balance later. CSRF is write-only, and that's enough.

**CSRF vs XSS — don't mix them**
- **XSS:** attacker's *code runs* inside the trusted site.
- **CSRF:** attacker's site *triggers a request*; no code runs on the target site, and no data is read back.
XSS is strictly stronger — a site with XSS doesn't need CSRF, the script can just do everything directly.

**The fix — prove the request came from your own page**

**1. Anti-CSRF token (the main fix).** When the server renders your transfer form, it embeds a secret, random, per-session value:
```html
<input type="hidden" name="csrf_token" value="a8f3...random...">
```
Every state-changing request must include it, and the server checks it. The attacker's auto-submitted form **doesn't know your token** — and can't read it, because reading it would require reading the bank's page from their site, which the same-origin policy forbids. Forgery fails the check. Notice the pattern again: a secret the attacker cannot predict or read, checked on the server.

**2. SameSite cookies (browser-level defence).** Mark the session cookie:
```
Set-Cookie: session=...; SameSite=Lax
```
Now the browser **refuses to send the cookie at all** on cross-site POSTs. The forged request arrives with no login — dead. `Strict` is stronger still.

**3. Supporting checks:** verify `Origin`/`Referer` headers on sensitive requests, require re-entering the password for critical actions, and never change state on a GET request — GETs must only read.

Token-based APIs using an `Authorization` header instead of cookies are largely immune by design: a foreign site can't add your custom header, and there's no cookie to auto-send.

---

## Memory Map — #4 Cross-Site Request Forgery (CSRF) (tiny)

```
#4 CSRF — attacker's site borrows the victim's BROWSER
  needs 3 things: victim logged in · browser auto-sends cookies ·
                  a state-changing request an attacker page can trigger
  attacker CANNOT read the response (same-origin policy) —
  the damage is the ACTION, not stolen data
  FIX: anti-CSRF TOKEN (attacker site can't know it) ·
       SameSite=Lax/Strict cookies · Origin/Referer checks (supporting) ·
       NEVER change state on GET
  one line: the request is real, the INTENT is forged
```
