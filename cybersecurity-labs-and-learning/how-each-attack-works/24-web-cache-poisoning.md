# Lesson 24 — Web Cache Poisoning

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**First, what a web cache is (the 30-second model)**
Big sites don't rebuild every page for every visitor. A **cache** — a CDN edge server (Cloudflare/Akamai/Fastly), a reverse proxy (Varnish/Nginx), sometimes the browser itself — sits in front of the origin server and *stores copies of responses*. Visitor 1 asks for `/home`; the cache fetches it from the origin once and keeps the copy. Visitors 2–10,000 get the stored copy: faster for them, cheaper for the site. To know which stored copy matches a new request, the cache computes a **cache key** — usually the URL (path + query string) plus a couple of chosen headers. **The entire attack lives in one gap: the response can depend on things that are NOT in the cache key.**

**The attack: poison the shared copy, once, for everyone**
```
1. Attacker requests:  GET /home
                       Header: X-Forwarded-Host: evil.com
2. The app builds the page USING that header (e.g. it generates
   links/scripts as https://evil.com/app.js) — but X-Forwarded-Host
   is NOT part of the cache key.
3. The cache stores the response under the key "/home".
   The stored copy now points at the attacker's server.
4. Every real visitor who asks for /home receives the POISONED
   copy — the cache serves it happily; the origin never sees them.
5. Victims' browsers load the attacker's script from the trusted
   page → stored-XSS-grade damage (#2), at population scale,
   until the cache entry expires or is purged.
```
Compare the scale with everything before it: XSS needed each victim to receive the payload; clickjacking needed each victim to visit the evil page. Cache poisoning needs the attacker to make **one request** — the *infrastructure itself* then delivers the payload to every subsequent visitor, from the real domain, over the real TLS connection. The attacker has stopped attacking users and started attacking the **supply chain of the page itself**.

**The core concept: keyed vs unkeyed inputs**
Anything that can change the response but isn't in the cache key is an **unkeyed input** — and each one is a poisoning candidate:
- **Headers** the app reflects or builds URLs from: `X-Forwarded-Host`, `X-Forwarded-Scheme`, `X-Original-URL`, custom tracking headers.
- **Query parameters** the cache ignores but the app honours (UTM-style params are usually ignored by the key — if the app *uses* one in the page, it's a door).
- **Cookies** that alter the page (language, A/B bucket) when the response is cached as if public.
- **Fat GET / parameter cloaking tricks:** duplicate parameters, semicolon separators, encoded characters — anywhere the cache and the origin *parse the same request differently* (the parser-mismatch theme from #16/#19, now between two servers). If the cache thinks the URL is `/home` and the origin thinks it's `/home;x=evil`, they disagree about what was stored — and disagreement is the exploit.

**Two flavours of outcome**
- **Poisoning with a malicious response** (above): defacement, injected scripts, fake login forms on the real domain — #23's laundered trust, except the fake content is served *by* the real site, no second hop at all.
- **Cache deception** (the mirror-image cousin): the attacker tricks the cache into storing something it should never have stored — e.g. a victim's *private* page (`/account` styled to look like a static asset) gets cached as public, and the attacker then fetches the cached copy and reads the victim's data. Poisoning = bad content stored for everyone; deception = private content stored for anyone. Same root: cache and origin disagreeing about what a response *is*.

**Why it happens**
Three parties — browser, cache, origin — each with their own parsing and their own idea of the request, glued together by configuration nobody fully owns. The app developer uses `X-Forwarded-Host` trusting the proxy set it honestly; the proxy passes client headers through; the cache keys on URL alone because that's the default. Nobody wrote a bug exactly; the *composition* is the bug — the same shape as #21's gadget chains (innocent parts, malicious composition), one level up the stack.

**The fix**
1. **Make the cache key honest:** anything the origin uses to build a response must be in the key (CDNs let you add headers/cookies to the key) — or better, the origin must **stop varying responses by unkeyed inputs**: don't build pages from `X-Forwarded-*` headers unless the trusted proxy *overwrites* them (never passes the client's version through).
2. **Never cache personalised/authenticated responses as public** — correct `Cache-Control: private/no-store` on anything user-specific; this also kills cache deception's main path.
3. **Align the parsers:** cache and origin should normalise URLs/parameters the same way; reject ambiguous requests (duplicate params, stray semicolons) at the edge.
4. **Treat cache configuration as security configuration:** who can purge, what's keyed, TTLs on error responses (a cached 404/redirect is its own mini-attack), and monitoring for cache-hit responses that differ from origin output.
5. **Defence in depth:** CSP (#2) limits what a poisoned page's injected script can do; short TTLs on HTML limit how long a poisoning lives.

**Thread:** the UI-trust family lied to one user at a time through the *real* site. Cache poisoning skips the lying-to-users step and corrupts the *source they all drink from* — one request, thousands of victims, real domain, real certificate. Trust, once again, is the payload — now wholesale instead of retail.

Next is **#25 — Credential Replay**: back to tokens — what happens when a captured credential (not guessed, not cracked) is simply *played again*.

---

## Memory Map — #24 Web Cache Poisoning (tiny)

```
#24 WEB CACHE POISONING — corrupt the copy EVERYONE is served
  cache model: CDN/proxy stores responses; visitors get the copy.
  cache KEY (usually URL + a few headers) picks which copy matches.
  THE GAP: the response can depend on things NOT in the key.

THE ATTACK (one request, population scale)
  attacker: GET /home  +  X-Forwarded-Host: evil.com
  app builds page using the header (script src → evil.com)
  header is UNKEYED → cache stores poisoned page under "/home"
  every later visitor gets the attacker's page from the REAL
  domain, real TLS — stored-XSS damage (#2) without per-victim work

UNKEYED INPUTS = poisoning candidates
  reflected headers (X-Forwarded-Host/Scheme, X-Original-URL)
  query params the key ignores but the app uses
  cookies that change the page (language, A/B bucket)
  parser mismatches: duplicate params, ; separators, encodings —
    cache parses it one way, origin another (cf. #16/#19)

MIRROR COUSIN — CACHE DECEPTION: trick the cache into storing a
  PRIVATE page (account data dressed as a static asset) as public;
  attacker fetches the "cached copy" and reads the victim's data.
  poisoning = bad content for everyone · deception = private
  content for anyone. Same root: cache ≠ origin on what this IS.

WHY: three parsers (browser/cache/origin), config nobody fully
  owns, defaults everywhere. No single bug — the COMPOSITION is
  the bug (cf. gadget chains, #21).

FIX
  key honestly: everything the response varies by goes in the key —
    or origin stops using unkeyed inputs; trusted proxy OVERWRITES
    X-Forwarded-* instead of passing the client's through
  never cache personalised responses as public (Cache-Control:
    private/no-store on anything user-specific)
  align cache/origin parsing; reject ambiguous requests at edge
  cache config IS security config: keys, TTLs, purge rights, diffs
  depth: CSP blunts injected scripts · short HTML TTLs shorten it

THREAD: UI-trust family lied retail (one user at a time); cache
  poisoning lies WHOLESALE — trust corrupted at the source.
NEIGHBOURS: #2 stored XSS (the damage) · #23 (trust, retail) ·
            #25 Credential Replay (captured credentials, replayed)
```

---

### Follow-up — why does the cache serve `/home` without checking the domain? (user's question, 2026-12-26)

Because in the cache's world, the domain question was **already answered before the request arrived** — twice over:

1. **DNS + the cache's own configuration.** A CDN/reverse-proxy cache is set up *per website*: this cache (or this configuration inside a shared CDN) exists to serve `bank.example` and nothing else. Traffic reaches it *because* the visitor asked for bank.example. So the cache doesn't store "a page called /home" in some global soup — it stores "bank.example's /home," inside bank.example's own bucket. Asking "which domain?" on every request would be redundant; the bucket *is* the domain.
2. **The `Host` header agrees.** Every request the cache receives for this bucket carries `Host: bank.example` — the attacker's request included. Nothing about the domain looks wrong, because the domain genuinely *is* right.

So where did `evil.com` sneak in? **Not in the domain — in a different header the cache wasn't watching.** The attacker's request says `Host: bank.example` (true, and what the cache keys on) *and* `X-Forwarded-Host: evil.com` (a side-note header meaning "the original host the client asked the proxy for"). The cache ignores that header — it's not in the cache key — but the **origin app reads it** and builds the page's links/scripts from it. The cache then stores the finished page under `/home` in bank.example's bucket, never knowing the page's *contents* were built from an attacker's value. The cache checked the envelope (right domain, right path); the poison was in the letter.

Put simply: **the cache verifies where the request is going; it does not audit what the origin put in the response.** Domain-checking happens by architecture (DNS, per-site config, Host), not per response — and the attack lives entirely *inside* a response whose domain and path are perfectly legitimate. (Shared caches/CDNs serving many domains do include the host in the key — but that separates one site's bucket from another's; it does nothing about a poisoned page inside the correct site's own bucket, which is the #24 case.)

---

### Follow-up — what "origin" means, and the whole flow step by step (user's question, 2026-12-26)

**Vocabulary first.** Three actors:
- **The origin** (origin server / "the origin app"): the website's *real* server — the actual application (e.g. the Flask/Node/Java app plus its database) that *creates* pages. "Origin" = where the content originally comes from. It is usually one (or a few) machines in one place.
- **The cache**: a middleman server (CDN edge / reverse proxy) sitting *between* visitors and the origin, usually in many cities near visitors. It keeps copies so the origin doesn't have to rebuild the same page for everyone.
- **The visitor's browser.**

**Normal flow, cache miss (first visitor):**
1. Visitor types `bank.example/home`. DNS points them not to the origin but to the nearest **cache**.
2. Cache checks its store: "Do I have a fresh copy of `/home`?" — No (a *miss*).
3. Cache forwards the request to the **origin**.
4. The origin app *builds* the page: runs its code, queries the database, assembles the HTML.
5. Origin sends the finished page back to the cache, with storage instructions (e.g. "you may keep this copy for 5 minutes").
6. Cache **stores the copy** and delivers it to visitor 1.

**Normal flow, cache hit (visitors 2–10,000):**
1. Visitor asks the cache for `/home`.
2. Cache has a fresh copy → serves it **directly**. Steps 3–5 never happen; the origin is never contacted and never knows these visitors came. (This is also why a poisoned copy is so powerful: the origin can't see or stop the traffic it never receives.)

**The poisoning flow, step by step:**
1. **Attacker** sends the *first* request for `/home`, adding the side header `X-Forwarded-Host: evil.com` (Host header still says bank.example, so routing is normal).
2. Cache: miss → forwards the request, header included, to the origin.
3. Origin app builds the page — and because its code builds script/link addresses from `X-Forwarded-Host`, the finished HTML contains `https://evil.com/app.js`. The origin doesn't know that value came from an attacker; as far as it can tell, it's just a header.
4. Origin returns the poisoned page. Cache **stores it under `/home`** (the header isn't part of the cache key, so nothing distinguishes this copy) and serves it to the attacker.
5. Every subsequent visitor gets a **hit** — the stored poisoned copy — and their browser loads the attacker's script from the real bank page.
6. The poison lives until the copy's storage time (TTL) expires or someone purges the cache.

So "origin app" in the lesson = the real application on the origin server — the only actor that *creates* content, and therefore the only place the poison can enter. The cache never creates anything; it only repeats what the origin once said.

---

### Follow-up — what `X-Forwarded-Host` means (user's question, 2026-12-26)

The user's summary, confirmed with one sharpening: it is tricking the **origin** into *building* a bad page, which the **cache** then innocently stores and repeats. Two different servers get tricked in two different ways.

**Why the header exists.** When a proxy/CDN sits in front of the origin, the request that finally arrives at the origin has been *re-addressed*: the origin sees the proxy's connection, not the visitor's original request. But the origin often needs to know what the visitor *originally asked for* — e.g. to build absolute links/redirects with the right public domain. So proxies pass the original values along in `X-Forwarded-*` headers ("X-Forwarded-" ≈ "the original value, forwarded for your information"):
- `X-Forwarded-Host` — the **host/domain the client originally requested** (the value that was in their `Host` header before proxies got involved).
- `X-Forwarded-For` — the client's original **IP address**.
- `X-Forwarded-Proto` — the original **scheme** (`http`/`https`).

Legitimate use: one origin serving many domains (or behind a load balancer) asks "which public domain was this request for?" and builds the page's URLs with that domain.

**The flaw:** these headers are just text in the request — *anyone* can write them, including a client talking to the proxy (or directly to a misconfigured origin). They are trustworthy **only if the trusted proxy overwrites them** with the true values on the way through. If the proxy passes the client's version along, an attacker simply writes `X-Forwarded-Host: evil.com` themselves — and the origin, believing it's learning the original domain, builds its page with the attacker's domain. That belief, plus the cache key ignoring the header, is the whole #24 mechanism.

---

### Follow-up — does the origin fetch from evil.com? Why does it write `evil.com/app.js`? Why not hardcode the domain? (user's questions, 2026-12-26)

**Does the header make the origin fetch anything from the bad site? No.** The header is a text label, not a fetch instruction. The origin only *prints* the value into the page it builds (`<script src="https://evil.com/app.js">`). The chain is: **origin writes it → cache stores it → victims' browsers fetch it.** (Contrast #8 SSRF / #19 XXE, where the server itself does the fetching.) Picture: the origin is a printer tricked into printing a bad phone number in a newspaper; the cache is the warehouse; the readers dial the number. The printer never dials.

**Why does the origin write the attacker's domain into the script tag?** Because the page is generated from a template with a blank: `<script src="https://{HOST}/app.js">`. The filename is the app's own; the `{HOST}` blank is filled at build time from `X-Forwarded-Host`, because — sitting behind the proxy — the origin cannot see the visitor's original domain directly; that header is its only source for it. Honest request → blank filled with `bank.example` → correct script address. Forged header → blank filled with `evil.com` → the same filename on the attacker's domain, where the attacker has placed their own malicious `app.js` waiting. The origin asked "what domain are we?" and believed a stranger's answer.

**"Couldn't the origin just hardcode its domain? Isn't taking it from a request header wrong practice?" — Yes, essentially correct.** Trusting a client-controllable header for anything that ends up in the page *is* the wrong practice at the heart of #24. Hardcoding/configuring fails only in the cases that made developers reach for the header in the first place: **one origin serving many domains** (white-label/multi-tenant products, regional domains, staging vs production) — a hardcoded domain breaks all but one of them; and proxy/l load-balancer setups where the app genuinely can't observe the public host. The correct practices, in order:
1. **Configure** the app with its known public domain(s) (a setting/allowlist) and build URLs from that — the header is never consulted. (Hardcoding's grown-up form.)
2. If the domain truly must come from the request, **validate it against an allowlist** of the domains the app actually serves; anything else is rejected/ignored.
3. If the header must be trusted, the **edge proxy must overwrite it** (strip the client's, write the true value) and the origin must accept it only from that proxy — "trust the header" is safe exactly when the client provably can't write it.

The general rule this teaches: **a header is input, and input is untrusted** (#1's lesson in a new costume) — the app treated a request header as configuration, and configuration supplied by the requester is not configuration at all.
