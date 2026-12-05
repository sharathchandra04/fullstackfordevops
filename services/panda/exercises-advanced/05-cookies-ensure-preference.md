# Exercise 5 — The cookie the server insists on

**API:** `GET /cookies/ensure-preference`
**You will learn:** server-enforced state, "ensure" semantics
(set only when needed), and the `HttpOnly` trade-off.

## What this API does

Panda wants your `preference` cookie to be exactly
`movie_gossip` (hardcoded in the code). Each call checks what you
sent:

- Cookie missing → server adds it: `"action": "added"`.
- Cookie present but different → server overwrites it:
  `"action": "restored"`.
- Cookie already correct → server does nothing:
  `"action": "already_present"` — and sends **no** `Set-Cookie`
  header at all.

The cookie is deliberately **not** `HttpOnly`, so you can see and
edit it in browser DevTools — that visibility is the exercise.

## The theory

Exercises 3–4 showed cookies as client-carried notes the server
*reads*. This API flips the direction: the server *enforces* a
value. The pattern is called **ensure** (or reconcile): compare
desired state with actual state, act only on the difference. It
is the same idea behind infrastructure tools like Terraform and
Kubernetes controllers — declare the desired state, converge
toward it, and do nothing when already converged. Note the
efficiency detail: when the cookie is correct, no `Set-Cookie`
header is sent. Re-setting an identical cookie on every response
would also work, but wasteful chatter is a real cost at scale.

`HttpOnly` is a cookie flag that hides the cookie from JavaScript
(but not from the browser's own DevTools). It protects session
cookies from being stolen by malicious scripts. Panda leaves it
off here *for teaching* — you need to edit the cookie to do the
exercise. A production session cookie should have it on.

## Real-world scenario

"Ensure" — compare desired state with actual state, act only
on the difference — is one of the most reused patterns in
software:

**Consent and policy enforcement.** When a privacy policy
changes, sites must re-ask consent. The mechanism is an ensure:
if the consent cookie's version is stale or missing, set it
back to "ask again". Feature-flag systems pin users to variants
the same way, and A/B frameworks repair assignments that drift.

**Self-healing configuration.** Terraform, Ansible, and
Kubernetes controllers are ensure loops at infrastructure
scale: declare desired state, observe actual state, reconcile
the difference, repeat. This cookie API is that loop in 20
lines: `movie_gossip` is the declared state, your cookie jar is
the observed state, `added`/`restored` are reconciliations, and
`already_present` is "no changes needed" — Terraform's "no
changes. Your infrastructure matches the configuration."

**Drift repair in clients.** Mobile apps and browsers corrupt
stored state (partial writes, version skew, user tinkering).
Servers that ensure critical client state on each contact —
rather than assuming it — recover gracefully instead of failing
mysteriously. The cost discipline matters too: sending
`Set-Cookie` only when something changed saves bytes on every
response, which at CDN scale is real money and real latency.

**The HttpOnly lesson.** This cookie is readable by JavaScript
because the exercise needs you to edit it. Production session
cookies set `HttpOnly` so a cross-site scripting (XSS) bug
cannot read and exfiltrate them. Knowing which cookies may be
script-readable (preferences the UI needs) and which must not
(session IDs) is a standard security-review checkpoint.

## The exercise

1. Make sure you have no `preference` cookie (delete it in
   DevTools if present), then call the API.
   **Checkpoint:** `"action": "added"`, and the cookie now exists
   with value `movie_gossip`.
2. Call it again without touching anything.
   **Checkpoint:** `"action": "already_present"`. Check the
   Network tab: the response has **no** `Set-Cookie` header this
   time.
3. Edit the cookie's value to `sports` in DevTools, then call
   again. **Checkpoint:** `"action": "restored"` and the cookie
   is `movie_gossip` again. You changed it; the server changed
   it back.
4. Delete the cookie entirely and call once more.
   **Checkpoint:** `"action": "added"` — the server notices the
   absence and re-creates it.
5. Think: the value is hardcoded in Panda's code. Where would a
   real system keep "the desired preference"?

## Three ways to do it

### Browser

Open `http://localhost:5000/cookies/ensure-preference` with
DevTools → Application → Cookies visible. Edit the value by
double-clicking it (step 3), delete with right-click (step 4),
and use the Network tab to confirm the missing `Set-Cookie`
header in step 2.

### curl

```bash
curl -i -c jar.txt http://localhost:5000/cookies/ensure-preference  # added
curl -i -b jar.txt http://localhost:5000/cookies/ensure-preference  # already_present, no Set-Cookie
curl -i -H "Cookie: preference=sports" http://localhost:5000/cookies/ensure-preference  # restored
```

`-i` is essential here: the *absence* of a header is the lesson
in step 2, and only raw headers show an absence.

### Postman

Send the request and watch the response body's `action` field;
use the cookie jar to edit/delete `preference` between sends.
Check the response **Headers** tab for `Set-Cookie` presence.

## Best way: Browser

The exercise is a conversation between you (editing the cookie)
and the server (restoring it), and DevTools makes both sides
visible at once. curl with `-i` is the best way to prove the
"no Set-Cookie when already correct" detail — do step 2 in curl
once. Postman works but the edit-send loop is slower.

## Check yourself — break it and see

1. **Case sensitivity.** Set the cookie to `Movie_Gossip` or
   `MOVIE_GOSSIP` and call.
   *Hint:* watch `action` and `found_value`.
   *Notice:* `restored` — the comparison is exact. Desired-state
   systems are literal; "close enough" is drift.
2. **Empty and whitespace values.** Try `preference=` (empty)
   and `preference= movie_gossip` (leading space, via curl
   header).
   *Hint:* predict `added` vs `restored` for each — is an empty
   cookie "present"?
   *Notice:* empty string is present-but-wrong (`restored`) —
   presence and correctness are separate checks. The leading
   space, though, is trimmed by the cookie parser, so
   ` movie_gossip` counts as correct (`already_present`).
   Parsers normalize input in ways you must know about before
   you rely on exact matching.
3. **Prove the missing header.** Call with the cookie intact
   using `curl -i`.
   *Hint:* search the response headers for `Set-Cookie`.
   *Notice:* absent. Now call with a wrong value and see it
   appear. Conditional headers are invisible in most tools'
   body views — raw headers are the only proof.
4. **Fight the server.** Write a tiny loop that sets the cookie
   to `sports` before every call (curl `-H "Cookie:
   preference=sports"` ten times).
   *Hint:* watch `action` every time.
   *Notice:* `restored` every time — the server wins every
   round because it re-checks every request. Ensure loops
   don't get tired; that's their power and their cost.
5. **Duplicate cookies.** Send `Cookie: preference=sports;
   preference=movie_gossip`.
   *Hint:* check `found_value` in the response.
   *Notice:* the first value wins — the server saw `sports`
   and restored. Duplicate cookie names (possible across
   paths/domains in real browsers) are a genuine production
   headache: the server sees one value and you must know
   which, and other stacks may pick differently.

**Think it through**

- Terraform prints "no changes" and does nothing. Where is the
  exact analog in this API, and why is doing nothing the
  correct, efficient behavior?
- The desired value is hardcoded. In production, where would
  "the desired preference" live, and what new failure modes
  appear when it can change? *Hint:* think versioning and
  rollout.
- Which of Panda's cookies should be `HttpOnly` in a real
  system, and which may stay readable? *Hint:* what breaks if
  JavaScript can read each one?
