# Lesson 22 — Clickjacking

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**A change of physics: the weapon is the user's own finger**
Everything since #16 attacked a parser. Clickjacking attacks no parser, injects nothing, and breaks no code. It abuses a legitimate browser feature — the ability to embed one page inside another (an `<iframe>`) — plus one visual trick: **transparency**. The attacker layers the victim site, invisible, over a decoy page, aligned so that the click the user *thinks* they're making on the decoy lands on a button on the real site underneath. The user's browser is logged in, the click is genuine, the action is real — only the user's *understanding of what they clicked* is false. Its formal name says it plainly: **UI redressing** — the interface was re-dressed so the same click means something else.

**The setup, step by step**
```
1. Victim is logged into bank.example (session cookie alive, #9).
2. Victim visits attacker.example — "Click here to claim your prize!"
3. attacker.example contains:
      <iframe src="https://bank.example/transfer?to=attacker&amount=500"
              style="opacity: 0; position: absolute; z-index: 2;">
   …positioned so the real "Confirm transfer" button sits exactly
   over the decoy's shiny "Claim prize" button.
4. Victim clicks what they SEE (the prize button).
   The click passes to the TOP layer — the invisible iframe.
5. bank.example receives a genuine click, from a genuine logged-in
   browser, on its genuine Confirm button. Transfer done.
```
Notice the ingredients are all from earlier lessons: the session cookie rides along because the iframe's requests are just the victim's browser talking to the bank (#9/#10); the action succeeds because, exactly as in CSRF (#4), the server sees an authenticated request from the right browser and cannot tell the *intent* was manufactured. Clickjacking is best understood as **CSRF's visual sibling**: CSRF forges the *request*; clickjacking forges the *click* — and unlike CSRF, it works even on actions protected by anti-CSRF tokens, because the user really is interacting with the real page, token and all. It can also chain multiple clicks (a "click sequence" walking a settings flow) and has a typing cousin — keystrokes can be redirected into an invisible framed form the same way.

**Why the same-origin policy doesn't save you**
The SOP stops the attacker's page from *reading or scripting* the framed page — the attacker can't see the bank page or click it with code. But SOP never stopped a page from being *displayed* inside another page, positioned, and made transparent. The attacker needs no access to the frame's contents; they need only geometry — the button's location is predictable because the real page's layout is public. The browser happily composites the layers and delivers the click to the top one. The gap is not in the code; it's between **what the user sees and what the browser clicks** — and browsers, by default, trusted the site to opt out of being framed.

**The fix — the site refuses to be framed**
1. **`X-Frame-Options: DENY`** (or `SAMEORIGIN`) — the classic response header: "no page (or only my own pages) may frame me." Browsers obey it by refusing to render the framed page at all; the invisible layer never loads, the attack collapses. 
2. **CSP `frame-ancestors`** — the modern replacement: `Content-Security-Policy: frame-ancestors 'none'` (or `'self'`, or an explicit allowlist of parents). More flexible than X-Frame-Options (per-page, multiple allowed parents) and the header new deployments should set; send both for older browsers.
3. **SameSite cookies as partial depth:** `SameSite=Lax/Strict` (#4) stops the session cookie from riding into a cross-site iframe in modern browsers — the framed bank page loads *logged out*, and a logged-out Confirm button transfers nothing. Genuinely helpful, but it's a side-effect defence, not the framing control itself — headers #1/#2 are the fix.
4. **Frame-busting JavaScript** (`if (top != self) top.location = self.location`) — the old client-side trick: the page detects it's framed and breaks out. Historically bypassable and unreliable compared to headers; mention it to recognise it in old code, not to rely on it.
5. **Design depth for the crown-jewel actions:** confirmations that *show what is being confirmed* ("Transfer $500 to X? Type the amount") resist redressing the way number matching resisted #15 — a click whose meaning is displayed at click-time is much harder to redress than a bare button.

**The thread to keep:** #4 forged intent at the request layer, #14 at the consent layer, #15 at the approval layer, #22 at the *perception* layer — the user did everything "right" and the interface itself lied. The defence pattern also rhymes: the honest party (the real site) must declare how it may be presented, and the platform enforces the declaration — headers as machine-checked statements of intent.

Next is **#23 — Open Redirect**: the last of the UI-trust family — when your own site's "redirect to…" parameter becomes the attacker's phishing launchpad.

---

## Memory Map — #22 Clickjacking (tiny)

```
#22 CLICKJACKING (UI redressing) — the weapon is the user's finger
  no parser, no injection: an <iframe> + transparency + geometry
  victim site loaded INVISIBLE (opacity:0) over a decoy page,
  aligned so the decoy's button sits over the real one:
    user sees "Claim prize" → click lands on "Confirm transfer"
  ingredients: live session cookie rides in (#9/#10) + a genuine
  click from the genuine browser → server sees a perfect request

vs CSRF (#4): CSRF forges the REQUEST, clickjacking forges the
  CLICK — so it beats anti-CSRF tokens (user really uses the real
  page, token included). Chains: multi-click flows, keystroke
  redirection into invisible framed forms.

WHY SOP DOESN'T SAVE YOU: same-origin policy blocks READING/
  SCRIPTING the framed page — never blocked DISPLAYING it framed,
  positioned, transparent. Attacker needs only the button's
  GEOMETRY (public layout), not access to the frame.

FIX — the site refuses to be framed
  X-Frame-Options: DENY / SAMEORIGIN (classic header)
  CSP frame-ancestors 'none' / 'self' / allowlist (modern, send both)
  SameSite cookies = partial depth: framed page loads logged OUT
  frame-busting JS (top != self) — legacy, bypassable, don't rely
  design depth: confirmations that DISPLAY the action at click time
    resist redressing (cf. number matching, #15)

THREAD: intent forged at a new layer each time — request #4 ·
  consent #14 · approval #15 · PERCEPTION #22. Defence rhymes:
  the real site declares how it may be presented; browser enforces.
NEIGHBOURS: #4 CSRF (request sibling) · #23 Open Redirect (your own
            site's redirect parameter as phishing launchpad)
```

---

### Follow-up — do the cookies really go? (user's questions, 2026-12-25)

The user's model, confirmed: you visit the evil page; the bank site sits framed on top of it with `opacity: 0`; you click the visible "prize," but the click lands on the invisible "Send Money" button. Correct — and the natural next question: **will the bank's cookies actually be sent, given the same-origin policy?**

**Yes — because the same-origin policy governs *reading*, not *sending*.** SOP stops the evil page's JavaScript from reading or scripting the framed bank page (different origin). It has never stopped the browser from *making requests* to another origin or attaching that origin's cookies. Cookie attachment is decided by the **destination** of the request: the click happens *inside* the iframe, so the resulting request goes to `bank.example`, and the browser attaches `bank.example`'s cookies to requests to `bank.example` — no matter what page is doing the framing. From the browser's and the bank's point of view, this is just the user using the bank's own page; the framing page is not a party to the request at all.

**The modern nuance:** `SameSite=Lax` (now the default in major browsers when a site sets no attribute) withholds cookies on *cross-site subresource/POST* contexts, and `Strict` withholds them cross-site entirely — so a framed page may load **logged out** today, which is why #22 lists SameSite as real but *partial* depth. The primary fix remains the framing headers (`X-Frame-Options` / CSP `frame-ancestors`): they stop the bank page from rendering inside the evil page at all, rather than relying on the cookie not riding along.

---

### Follow-up — SameSite=Lax vs Strict: when do cookies travel? (user's question, 2026-12-25)

**The concept.** `SameSite` is an attribute the *site* sets on its cookie (`Set-Cookie: session=…; SameSite=Lax`), and the *browser* enforces it at send time: before attaching the cookie to a request, the browser asks one question — **is the site that initiated this request the same "site" as the site the request is going to?** "Site" = the registrable domain (eTLD+1): `app.bank.com` and `bank.com` are the *same site*; `evil.com` and `bank.com` are *cross-site*. (Stricter than "origin": subdomains differ in origin but share a site.) If the answer is cross-site, the attribute decides whether the cookie rides:

| Request situation | Strict | Lax | None (+Secure) |
|---|---|---|---|
| Same-site request (you're on bank.com / its subdomain) | ✅ sent | ✅ sent | ✅ sent |
| Cross-site **top-level GET navigation** (click a link on another site → bank.com loads as the main page) | ❌ **not sent** | ✅ sent | ✅ sent |
| Cross-site **iframe / image / fetch / XHR** (bank.com embedded inside evil.com) | ❌ not sent | ❌ not sent | ✅ sent |
| Cross-site **form POST** (evil.com form posts to bank.com) | ❌ not sent | ❌ not sent | ✅ sent |

**Strict** = "this cookie only exists while the user is already on my site." Maximum protection — CSRF (#4) and clickjacking both starve, because any request arriving from another site arrives *logged out*. Cost: following a genuine link from email/another site to the bank lands you logged out on that first page load (you're authenticated again on the next in-site navigation) — annoying enough that most sites don't use Strict for the main session cookie.

**Lax** = the compromise, and the modern default when a site sets nothing: allow the cookie on the one cross-site journey that is (a) user-visible and (b) supposed to be read-only — a **top-level GET navigation** (clicking a link) — and withhold it from everything embedded or state-changing (iframes, subresources, cross-site POSTs). That split is why Lax blunts both CSRF (real attacks are cross-site POSTs) and clickjacking (the framed page loads logged out), while links to the site still arrive logged in. It is *partial* defence, not the fix: it depends on state changes never riding GET (a site with a GET endpoint that changes state is still exposed via the navigation case) — which is why #22's framing headers remain the primary control and #4's tokens remain the CSRF control.

**None** = "send it everywhere, that's the point" — for cookies that exist to work cross-site (embedded widgets, SSO/payment iframes). Browsers require `SameSite=None` cookies to also be `Secure` (HTTPS only), so opting out of the protection at least can't be done over plaintext.

**The protective idea, generalised:** the server cannot control who *links to, frames, or posts at* it — but it can declare, in the cookie itself, the contexts in which its identity token may be presented, and the browser enforces the declaration at the moment of sending. Same pattern as #22's framing headers: the honest party declares; the platform enforces.

---

### Follow-up — Lax in simple language (user asked for it plainly, 2026-12-25)

"Cross-site" here means: you are sitting on **Site A** (facebook.com) and something makes your browser talk to **Site B** (bank.com). Lax answers one question: *should the browser attach your bank cookie to that A→B request?* It depends on **how** the request happens:

- **Way 1 — you click a link and LEAVE A.** The bank's page fills your whole screen; you are now visibly *on* the bank. → **Lax sends the cookie.** You arrive logged in. This is the one cross-site journey Lax allows: it's visible, deliberate, and merely opening a page (GET) is supposed to change nothing.
- **Way 2 — B is used secretly INSIDE A's page.** An invisible iframe (clickjacking), a hidden auto-submitted form (CSRF), a background request — you never left A and can't see B. → **Lax sends nothing.** The bank sees a logged-out stranger: the form submits anonymously, the framed page is a login page, the "Send Money" button is useless.

One sentence: **if the user is openly travelling to the site, carry their login; if another page is secretly using the site in the background, send nothing.** The weakness in the same plain words: Lax trusts that *visiting a page never changes anything* — a site with a `bank.com/delete-account` link that acts on GET breaks that trust, which is why the real fixes (CSRF tokens #4, framing headers #22) still exist.
