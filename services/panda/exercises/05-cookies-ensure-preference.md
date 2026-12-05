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

Servers enforce cookie state constantly: re-issuing a consent
cookie when policy changes, pinning a user to a feature-flag
variant, refreshing a "last seen version" marker, or repairing a
corrupted preference. The ensure pattern also appears wherever a
system must heal drift: config management, health-check
remediation, cache warming. Recognizing "compare, then act only
if different" is a transferable DevOps instinct.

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

## Check yourself

- Why does the server skip `Set-Cookie` when the value is already
  correct? Name one cost of always sending it.
- This cookie is not `HttpOnly`. Which Panda cookies *should* be
  `HttpOnly` in a real system, and why?
- "Ensure" compares desired vs actual state. Where else in
  DevOps have you seen this exact pattern?
