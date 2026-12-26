# Lesson 23 — Open Redirect

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**The smallest lesson in the course — and one of the most used**
An open redirect is a single careless feature: a page on a trusted site that sends the browser wherever a URL parameter says to go.
```
https://bank.example/login?next=https://bank.example/dashboard     ← intended use
https://bank.example/login?next=https://bank-examp1e.com/login       ← the attack
```
The site takes the `next` / `redirect` / `returnUrl` / `continue` parameter and issues a redirect to it **without checking where it points**. That's the entire vulnerability. No injection, no parser, no broken crypto — just a trusted domain lending its name to a journey that ends somewhere else.

**Why a mere redirect is dangerous — trust is the payload**
Users (and mail filters, and corporate link scanners) judge a link by its **domain**. A phishing email carrying `bank-examp1e.com` gets deleted; the same email carrying **`bank.example/login?next=…`** passes the human check *and* often the automated one — the link genuinely is the real bank. The victim clicks, lands briefly on the real bank (maybe even logs in for real), and is then bounced to a pixel-perfect fake bank page saying "session expired, log in again" — where they type their credentials a second time, into the attacker's site. The open redirect didn't steal anything; it **laundered the link's trust**. The victim's own correct habit — "check the domain before clicking" — was defeated by a domain that told the truth about the first hop and nothing about the second.

**The second use: OAuth's soft underbelly**
Remember #14's rule: the authorization server must match `redirect_uri` **exactly**. Open-redirect thinking is why. If a provider (or an app's own login flow) allows loose redirect targets — a registered URI that's itself an open redirector, a `redirect_uri` checked by prefix, a post-login `next` that isn't validated — the attacker routes the callback, **with its `code` or tokens attached**, through the trusted site and out to themselves. The trusted site becomes the delivery service for stolen authorization codes. Every "redirect URI must be an exact string match" rule in OAuth exists because somewhere, a redirect parameter was trusted.

**Other, lesser uses**
- **Chaining:** an open redirect on a whitelisted domain can carry a victim past URL allowlists into internal tools ("only links to our domain are permitted" — and the domain happily forwards anywhere).
- **Token/referrer leakage staging:** bouncing through attacker pages with sensitive parameters still in the URL (#10's URL-leak lesson, given a ride).
- **SEO/reputation abuse:** trusted domains redirecting to spam — minor, but it's how the bug often gets noticed.

**Why it happens**
Because redirects-after-login are a genuine feature ("send the user back where they were going"), and the parameter *usually* contains a local path like `/dashboard`. The developer validates that a value exists, not where it leads. The mental model is "it's just a convenience parameter" — the same under-estimation pattern as #9's session IDs in URLs and #19's parser defaults: a small mechanism, trusted casually, carrying more weight than it was designed for.

**The fix — validate the destination, not the parameter**
1. **Best: don't take destinations from the user at all.** Map a short key to a fixed server-side target (`?next=dashboard` → lookup table). The user chooses from a menu the server wrote; arbitrary URLs become impossible to express.
2. **Allow only relative paths:** accept `/dashboard`, reject anything containing a scheme or host (`https://…`, `//evil.com/…` — note the protocol-relative `//` form, a classic bypass of naive "starts with /" checks). Parse the value as a URL and verify it has **no host component** before redirecting.
3. **If external destinations are genuinely needed, allowlist the exact hosts** (the #14 redirect_uri rule, generalised): exact match, no prefix/suffix games, no userinfo tricks (`bank.example@evil.com` — the real host is after the `@`, #8's lesson).
4. **Interstitial warning** for any remaining off-site bounce ("You're leaving bank.example for X — continue?") — the UX-layer defence: it returns the second hop to the user's attention, which is exactly what the attack needed hidden.
5. **Same discipline inside OAuth/OIDC config:** exact-match redirect URIs, no wildcards, and never register an endpoint that itself redirects openly.

**Placement in the family:** #22 lied about *what you were clicking*; #23 lies about *where you're going* — both spend the trusted site's reputation, neither touches its code. Together they close the UI-trust mini-family (#4 request, #14 consent, #15 approval, #22 perception, #23 destination).

Next is **#24 — Web Cache Poisoning**: from lying to one user at a time to lying to *every* user — one poisoned response, stored by the cache, served to thousands.

---

## Memory Map — #23 Open Redirect (tiny)

```
#23 OPEN REDIRECT — a trusted domain lending its name to a bad trip
  the bug: /login?next=<anything> redirects WITHOUT checking
           where "anything" points. That's the whole vulnerability.
  params in the wild: next · redirect · returnUrl · continue · url

WHY IT MATTERS — trust is the payload
  users + mail filters judge a link by its DOMAIN:
    bank-examp1e.com → deleted on sight
    bank.example/login?next=bank-examp1e.com → passes every check,
      victim lands on the REAL bank, then bounces to the fake
      "session expired, log in again" page → credentials typed
      into the attacker's site. The redirect LAUNDERED the link.
  the victim's correct habit ("check the domain") told the truth
  about hop 1 and nothing about hop 2.

SECOND USE — OAuth (#14): loose redirect targets route the
  callback (code/tokens attached) THROUGH the trusted site to the
  attacker. "redirect_uri = EXACT match" exists because of this.
  also: allowlist bypass by chaining · token leakage rides (#10)

FIX — validate the DESTINATION, not the parameter
  BEST: no user destinations — key → fixed server-side target map
  relative paths ONLY: /dashboard ok; reject scheme/host —
    incl. protocol-relative //evil.com (the classic bypass)
  external truly needed → exact-host allowlist; beware
    bank.example@evil.com (real host sits after the @, #8)
  interstitial "you are leaving…" page for any off-site bounce
  OAuth config: exact-match redirect URIs, no wildcards, never
    register an endpoint that itself redirects openly

THREAD — the UI-trust family closes: request #4 · consent #14 ·
  approval #15 · perception #22 · DESTINATION #23. None of them
  broke code; all of them spent the site's reputation.
NEIGHBOURS: #22 Clickjacking · #24 Web Cache Poisoning (one
            poisoned response served to thousands)
```

---

### Follow-up — "laundered trust," step by step (user asked, 2026-12-26)

The habit everyone is taught: *check the domain before you click.* A link to `bank-examp1e.com` (sneaky `1` for `l`) gives phishing away at a glance — so the attacker's problem is that their link *looks* fake. The open redirect solves it: the phishing link is built on the **real** domain — `bank.example/login?next=https://bank-examp1e.com/login` — with the poison hidden in the parameter, where nobody looks. Every check then passes: the **user** hovers, sees the real bank domain, clicks; the **mail filter/scanner** sees a trusted domain and allows it. The victim lands on the *real* bank (maybe even logs in for real — which helps the trick), then the bank follows its own `next` instruction and bounces them to the fake bank's "session expired, log in again" page, where they type their credentials a second time — into the attacker's site. **Laundered** = dirty thing passed through a clean thing so it comes out looking clean, like dirty money through a legitimate business. The victim did nothing wrong: the domain check answers *"where does this link start?"* and the attack lives in *"where does it end?"*

### Follow-up — OAuth's soft underbelly, with the To-Do app (user asked, 2026-12-26)

In the #14 flow, Google returns the user to the app's `redirect_uri` **with the authorization `code` attached in the URL** — so whoever controls where that redirect may go controls where codes get delivered. Loose checking breaks three ways: **(1) Prefix matching** — registered `https://todo.example.com`, requested `https://todo.example.com.evil.com/callback` "starts with it" and is allowed; the code lands on evil.com. **(2) The registered target is itself an open redirector** — callback sent to `todo.example.com/leave?next=https://evil.com/collect`; Google sees the trusted domain and delivers; the app then bounces the browser, code still in the URL, to the attacker, who reads it from their server logs. The trusted site acted as the delivery van for its own stolen code. **(3) The app's own unvalidated post-login `next`** — same theft with no provider mistake; the app robs itself. The cure is #14's rule: **exact string match** on the redirect_uri, character for character — every attack above needs the destination to be *almost* right, and exact matching leaves no "almost."
