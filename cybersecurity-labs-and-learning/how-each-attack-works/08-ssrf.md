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
