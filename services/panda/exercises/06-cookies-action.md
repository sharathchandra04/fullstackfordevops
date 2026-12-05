# Exercise 6 — Create and delete cookies

**API:** `GET /cookies/action?action=create` and
`GET /cookies/action?action=delete`
**You will learn:** how cookie deletion actually works (the
server cannot reach into your browser), and how multiple cookies
coexist.

## What this API does

- `?action=create` — adds one cookie with a random name like
  `treat_482910` and a random value. Call it five times and you
  have five treat cookies.
- `?action=delete` — picks **one of the cookies you sent, at
  random**, and deletes it. Any cookie is eligible — treats,
  `visits`, `preference`, even a session cookie.
- Any other action (or none) → `400` error explaining the two
  valid actions.

## The theory

A server cannot delete a cookie directly — the cookie lives in
your browser, and the server has no remote control over it.
Deletion is a polite fiction: the server sends the same cookie
again with `Max-Age=0` (or an expiry in the past), and the
browser, seeing an already-expired cookie, removes it:

```
Set-Cookie: treat_482910=; Max-Age=0; Path=/
```

Two details make this work: the name, domain, and path must match
the original cookie, and the browser does the actual deleting.
This is also why "log out" in real systems does two things:
deletes the cookie this way *and* invalidates the server-side
session — either alone leaves a door open.

The randomness is a teaching device: because the server deletes a
random cookie from whatever you sent, you learn that the server
only knows about cookies the client chose to send, and that
cookie names are just keys in a small client-side store.

## Real-world scenario

Cookie creation and deletion look trivial until they run a
production system:

**Logout.** Clicking "log out" must clear the session cookie —
via this exact `Max-Age=0` re-send — *and* invalidate the
server-side session. Systems that only delete the cookie leave
the session alive for anyone who saved the value; systems that
only invalidate server-side leave a dead cookie being presented
forever. Both halves are required, and Exercise 8 shows the
server half.

**Consent withdrawal and erasure.** Privacy regulations
(GDPR's right to erasure, consent withdrawal) require actually
removing tracking cookies, not just stopping new ones. The
deletion mechanics here — same name, same path, expired — are
the compliance mechanism. The classic failure: the cookie was
set with `Path=/app` but deletion is attempted at `Path=/`, the
browser keeps the original, and the "deleted" tracker quietly
returns. Path/domain mismatch on delete is a top-three cookie
bug in production.

**Cookie bloat.** Every cookie is sent on *every* request to
its domain — including images, scripts, and API calls. Sites
that accumulate cookies (a treat here, a tracker there) inflate
every request header until servers reject them (`431 Request
Header Fields Too Large`). Cookie hygiene — knowing what you
set, expiring what you don't need — is a real performance and
reliability concern, and this API lets you feel the jar fill
up.

**Migration.** Renaming a cookie or moving it between
subdomains means: set the new one, delete the old one, handle
users who arrive with either. The random-delete chaos here is
a safe sandbox for the state combinations migrations must
survive.

## The exercise

1. Call `?action=create` three times.
   **Checkpoint:** three `treat_XXXXXX` cookies exist (check
   DevTools or the jar), each with a different name and value.
2. Call `?action=delete`.
   **Checkpoint:** the response names the deleted cookie, and it
   is gone from your cookie store. The other two remain.
3. Call `?action=delete` repeatedly until the treats are gone.
   **Checkpoint:** each call removes exactly one. Notice: once
   treats run out, the random pick may hit `visits` or
   `preference` from earlier exercises — watch them disappear.
4. Call with `?action=banana` and with no action at all.
   **Checkpoint:** `400` with an error naming the valid actions.
   Invalid input is rejected, not guessed at.
5. Delete until you have no cookies at all, then call
   `?action=delete` once more. **Checkpoint:** the server reports
   there was nothing to delete — it can only act on what you
   sent.

## Three ways to do it

### Browser

Visit `http://localhost:5000/cookies/action?action=create` and
refresh to accumulate treats; switch the URL to `action=delete`
and refresh to remove them one by one, watching the cookie list
in DevTools → Application → Cookies shrink. The Network tab shows
the `Max-Age=0` deletion header.

### curl

```bash
curl -b jar.txt -c jar.txt "http://localhost:5000/cookies/action?action=create"
curl -b jar.txt -c jar.txt "http://localhost:5000/cookies/action?action=delete"
cat jar.txt   # watch lines appear and disappear
```

curl's jar applies the same rule: a `Max-Age=0` cookie is dropped
from the file.

### Postman

Send the create URL a few times (Params tab makes switching
`action` easy), open the cookie jar to count treats, then send
delete and re-open the jar. The response Headers tab shows the
deletion `Set-Cookie`.

## Best way: Browser

Watching cookies appear and vanish in DevTools is the clearest
possible view of create/delete, and the Network tab exposes the
`Max-Age=0` mechanism. curl's jar file is a satisfying second
view — the cookie store as a plain text file you can `cat`.

## Check yourself — break it and see

1. **Fill the jar.** Call `action=create` 20 times.
   *Hint:* then call `/echo` and look at the `Cookie` header's
   size; count `cookies_present` in a delete response.
   *Notice:* every request now carries all 20 cookies. You are
   watching header bloat happen — the raw material of `431`
   errors.
2. **Delete until it hurts.** Keep deleting until the random
   pick kills `session_id` (create a session first, Exercise
   7), then call `/sessions/data`.
   *Hint:* watch `cookies_present` shrink each round.
   *Notice:* `400 no_cookie` — a random cookie deletion just
   logged you out. Cookie namespaces are shared; one feature's
   cleanup is another's outage.
3. **Delete with empty hands.** Clear all cookies, call
   `action=delete`.
   *Hint:* read the response carefully.
   *Notice:* `200` with "nothing to delete" — not an error.
   Deleting the absent is a no-op here; decide whether your
   APIs should treat it as success (idempotent) or failure.
4. **Watch the deletion header.** `curl -i -b jar.txt -c
   jar.txt "...action=delete"`, then `cat jar.txt`.
   *Hint:* find the `Set-Cookie` line with `Max-Age=0` and the
   missing line in the jar.
   *Notice:* deletion is an expired cookie, applied by the
   client. The server asked; curl (like a browser) complied.
5. **Break deletion on purpose.** Using DevTools, note a
   cookie's Path. Now reason: if Panda deleted with
   `Path=/cookies` instead of `/`, what would happen?
   *Hint:* you can't easily make Panda do this — instead,
   manually create a cookie at a different path via DevTools
   and see whether `action=delete` (which deletes at `/`)
   removes it.
   *Notice:* name+path+domain is the identity. Mismatched
   deletion silently fails — the production bug, reproduced.

**Think it through**

- Logout deletes the cookie but the session record survives
  (Exercise 8). An attacker saved the cookie value earlier.
  Are they logged in? What must logout do server-side?
- Why is "delete" implemented as "set expired" instead of a
  real delete command? *Hint:* who owns the cookie store, and
  what can the server actually control?
- A site sets 30 cookies. Estimate the header overhead per
  request and name two ways to reduce it. *Hint:* path scoping
  and domain scoping both limit where cookies travel.
