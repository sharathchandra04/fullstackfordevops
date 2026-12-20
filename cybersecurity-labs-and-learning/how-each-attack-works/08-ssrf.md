# Lesson 8 — Server-Side Request Forgery (SSRF)

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**What it is**
Every attack so far tricked the server into mishandling a *file*, a *query*, or a *command*. SSRF tricks the server into making a **network request** of the attacker's choosing.

Vulnerable pattern — any feature where the server fetches a URL you give it:
```python
# "Fetch a preview of this link" / "import image from URL" / webhook tester
data = requests.get(user_supplied_url)
```
The key fact: **the request comes from the server, not from you.** And the server sits in a privileged position — inside the company network / cloud VPC, where it can reach things your laptop never could. The attacker borrows the server's network position, the same way CSRF borrowed the victim's browser — except this borrower is far better placed.

**How people do it — the three classic targets**

**1. Cloud metadata — the big one, and the most relevant to your cloud/DevOps work**
Every AWS EC2 instance can reach a special link-local address that needs no password — it's trusted *because only something on the instance can ask*:
```
http://169.254.169.254/latest/meta-data/iam/security-credentials/
```
An SSRF input of that URL makes the *server itself* ask, and the response is the instance's own IAM credentials — temporary AWS keys. From there the attacker is inside your AWS account: S3 buckets, other services, sometimes full cloud takeover. This exact pattern caused real, famous breaches. The metadata service can't tell "the instance's own code asking" from "the instance tricked into asking by an outsider."

**2. Localhost admin services**
Servers routinely run internal-only endpoints that trust localhost completely:
```
http://localhost:8080/admin
http://127.0.0.1:2379/        (internal service ports — etcd, Docker, databases)
```
From the internet, those ports are firewalled off. From the server itself, via SSRF, they're wide open — and often unauthenticated, because "only local processes can reach this" was the entire security model.

**3. Internal network scanning**
Vary the IP/port in the supplied URL and watch the responses: a fast error, a slow timeout, and a real reply are three different answers. That leaks a map of the internal network — which hosts exist, which ports are open — one request at a time, all from the server's trusted vantage point.

**Blind SSRF**
If the fetched content is never shown back (the feature just says "done"), the attacker proves and maps targets by **timing** (open port answers fast, closed refuses fast, filtered hangs) or by pointing the URL at a server they control and watching *their* logs to confirm the server called out. Same family as blind SQLi and blind command injection: no output, so behaviour becomes the output.

**Bypasses — why "just block 169.254 and localhost" fails**
- **DNS rebinding:** the attacker's domain resolves to a harmless public IP when your code checks it, then to `127.0.0.1` a moment later when the request is actually made. Check-time and use-time see different answers.
- **Redirects:** the supplied URL is a clean public address — which replies with a 302 redirect *to* the metadata address. Your filter checked the first URL; the library obediently followed to the second.
- **URL parsing tricks:** `http://expected-site@169.254.169.254/` (everything before `@` is "userinfo", ignored), or the same IP written as a decimal/hex number (`2852039166`, `0xa9fea9fe`). Different parsers in the chain disagree about what the real host is.

**The fix — layered, because each single layer has a known bypass**

**1. Don't fetch user URLs at all, if you can avoid it.** Same move as traversal and inclusion: the user supplies an ID or a choice from a fixed set, the server owns the actual addresses.

**2. If you must fetch: allowlist, then validate the *resolved* address.**
- Only `https`, only hosts on an explicit allowlist.
- Resolve the hostname yourself, **reject any result in private / loopback / link-local ranges** (`10/8`, `172.16/12`, `192.168/16`, `127/8`, `169.254/16`), then connect to the IP you validated — don't let the HTTP library re-resolve (that gap is exactly what DNS rebinding exploits).
- Disable redirects, or re-run the full validation on every redirect hop.

**3. Fix the targets, not just the fetcher (defence in depth):**
- **IMDSv2 on AWS:** require a session token obtained by a PUT request with a custom header, and set the hop limit to 1. A plain SSRF GET can't produce that token, so metadata returns nothing. This one setting neutralises target #1.
- Internal services must **authenticate anyway** — "reachable only from inside" is not an authorisation check, as #3 IDOR already taught us.
- **Egress control:** the app server should only be able to reach the destinations it genuinely needs, through a proxy where possible — the mirror image of the egress filtering from the reverse-shell discussion.

Memory hook for the set so far: **CSRF borrows the victim's *browser*, SSRF borrows the server's *network position*.** Both are forgery — a trusted party is made to act — but the server is trusted by far more dangerous neighbours.

Next is **#9 — Session Fixation / Hijacking**: moving from attacking the server's requests to attacking the token that proves who a user is.

### Follow-up — the three bypasses, explained

All three bypasses exploit the same gap: **the thing you checked is not the thing that gets used.** Your filter examines one representation of the target; the actual request goes somewhere else. One by one:

**1. DNS rebinding — the answer changes between the question and the use**

Your defence code does this, in order:
```
1. Take the hostname:  files.attacker.example
2. Resolve it → 203.0.113.10   (a public IP — passes the "no private IPs" check ✔)
3. Fetch the URL → the HTTP library resolves the name AGAIN to actually connect
```
The trick is that step 2 and step 3 are **two separate DNS lookups**, and the attacker controls the DNS server for their own domain. They set the record's TTL (time-to-live) to **0 seconds** — "never cache this answer" — and their server answers differently each time it's asked:

```
1st lookup (your check):   files.attacker.example → 203.0.113.10   ✔ allowed
2nd lookup (the fetch):    files.attacker.example → 127.0.0.1     ← localhost!
```
Your check was honest. The fetch was honest. They just weren't looking at the same answer. This class of bug has a general name worth remembering: **TOCTOU — Time Of Check To Time Of Use.** Any "validate X, then later use X" sequence is suspect if X can change in between.

*Fix that actually works:* resolve **once**, check that IP, and then connect to **that exact IP** yourself (sending the hostname only as the `Host` header / TLS name). One lookup, one answer, no gap to rebind in.

**2. Redirects — you checked the first URL, the request ends at the third**

HTTP libraries follow redirects automatically — it's a convenience feature, on by default almost everywhere. So:
```
You check:   http://images.example/pic.jpg        → public, harmless ✔
Server says: 302 Redirect → http://169.254.169.254/latest/meta-data/
Library:     follows it without asking you, and returns the metadata
```
Your filter never saw the second URL — it only ever inspects the *input*. But the request's real destination is wherever the redirect chain *ends*, and the attacker controls the first server, so they choose where it ends. A chain can have several hops; only the last one matters, and it's the one nobody checked.

*Fix:* either **disable automatic redirects** for these fetches (handle a 3xx as an error — a URL-preview feature rarely needs them), or treat **every hop as a brand-new untrusted URL** and run the full check — scheme, allowlist, resolved-IP ranges — again on each one.

**3. URL parsing tricks — two readers, two different URLs**

A URL is a string, and every program in the chain — your filter, the HTTP library, a proxy — parses it with its own code. If two parsers disagree about which part is the host, the filter approves one destination and the library connects to another.

The `@` trick:
```
http://expected-site@169.254.169.254/
└──────┬───────┘ └────────┬───────┘
   "userinfo"            the actual HOST
```
By the URL standard, everything before `@` is a username, not the host. A human (or a sloppy filter doing "does it contain expected-site?") reads the left part as the destination. The browser/library correctly ignores it and connects to `169.254.169.254`.

The number-format trick — these are all **the same IP address**, `127.0.0.1`:
```
127.0.0.1        normal dotted form
2130706433       one big decimal number  (127×2²⁴ + 1)
0x7f000001       hex
0177.0.0.1       octal (0177 = 127)
```
Operating-system resolver functions quietly accept all of these forms. A blocklist written as text patterns — "block if it contains `127.0.0.1`" — sees four different strings and lets three through. The *filter* compared text; the *resolver* understood numbers.

*Fix:* never validate a URL as **text**. Parse it once with a real URL parser, extract the host, resolve it, and validate the resulting **IP as a number/range**. If the host string isn't a plain hostname or dotted IP your parser fully understands, reject it — exotic forms have no legitimate use in a fetch feature.

**The one sentence that unifies all three:** validate the thing the machine will *actually connect to* — the final IP, at the final hop, from the one resolution you performed — not the string the user handed you at the start.

### Follow-up — the egress sentence, explained

The sentence was: *"Egress control: the app server should only be able to reach the destinations it genuinely needs, through a proxy where possible — the mirror image of the egress filtering from the reverse-shell discussion."*

**First, the word "egress."** Network traffic has two directions, named from the network's point of view:
- **Ingress** = traffic coming **in** (a user visiting your website).
- **Egress** = traffic going **out** (your server calling some other address).

Firewalls historically obsessed over ingress — who may connect *to* us. Egress was left open: "our own server can call out to anything, it's *ours*." Both the reverse shell and SSRF live in that blind spot, because both attacks are the server making an **outbound** connection it shouldn't.

**What egress filtering is:** rules on the outbound path that say which destinations this server is allowed to reach — and deny everything else by default. Not "block these bad addresses" (a blocklist), but "allow only these needed ones" (an allowlist at the network level).

**Where the proxy comes in.** An *egress proxy* (forward proxy) is a single designated machine that is allowed to talk to the outside world. The app server itself gets **no direct outbound route at all** — when it wants to fetch something, it must hand the request to the proxy, and the proxy:
- checks the destination against the allowlist (only the payment API, the image CDN, etc.),
- makes the connection itself if allowed, refuses if not,
- logs every request in one place.

So instead of trying to perfectly police every server, you funnel all outbound traffic through one checkpoint whose whole job is that policing. For SSRF this is powerful: even if the application code is fooled into requesting `169.254.169.254` or an internal address, the request has to pass the proxy — which simply doesn't allow those destinations. The bug still exists in the code, but it has nowhere to go. (The same one-resolution/validation discipline from the bypass section applies at the proxy: it validates the final resolved IP, not the hostname string.)

**Why "mirror image" of the reverse-shell discussion:** the control is identical — *restrict what a server may connect out to* — pointed at two different attacks:
- **Reverse shell:** the outbound connection **is the attacker's channel in**. Egress filtering means the compromised server cannot call the attacker's listener, so the shell never connects.
- **SSRF:** the outbound request **is the attack itself**. Egress control means the tricked server cannot reach the metadata service or arbitrary destinations in the first place.

Different attack, same door. Both walk out of the building through the exit nobody was watching — egress filtering is simply putting a guard on that exit.

**The honest limitation:** egress control is a containment layer, not the fix for the code bug. The real fix is still not fetching unvalidated user URLs (allowlist + resolved-IP checks in the code). Egress filtering is what saves you on the day the code-level check has a bypass nobody thought of yet — which, per the three bypasses above, is a realistic day.

---

## Memory Map — #8 Server-Side Request Forgery (SSRF) (tiny)

```
#8 SSRF — attacker picks the URL, the SERVER fetches it
  borrows the server's NETWORK POSITION (inside the firewall)
  prizes: cloud metadata 169.254.169.254 → IAM credentials ·
          localhost admin services · internal network scanning ·
          BLIND SSRF (no response shown, still lands)
  FIX: ALLOWLIST destinations · check the RESOLVED IP against
       private ranges · IMDSv2 (token required) · egress proxy as
       the single checkpoint · no open egress
  BYPASSES (check what is USED, when it's used):
       DNS REBINDING = TOCTOU (check says public, fetch resolves private) ·
       REDIRECT chains (each hop re-checked or none are) ·
       URL-PARSING tricks (@ userinfo, decimal/hex/octal IPs)
```
