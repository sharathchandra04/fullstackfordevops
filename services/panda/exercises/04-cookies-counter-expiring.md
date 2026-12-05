# Exercise 4 — Cookies that expire

**API:** `GET /cookies/counter-expiring`
**You will learn:** cookie expiry, sliding expiration, and why
"stay logged in" windows work the way they do.

## What this API does

The same visit counter as Exercise 3, but on a `visits_short`
cookie with a **random lifetime between 60 and 300 seconds**,
re-rolled on every call. Each response reports
`expires_in_seconds` and `expires_at`. Keep calling and the count
climbs; stop calling for longer than the lifetime and the browser
deletes the cookie — your next visit starts again at 1.

## The theory

A cookie's `Max-Age` is a countdown the *browser* enforces. Two
expiry styles matter:

- **Absolute expiry** — dies at a fixed moment no matter what
  (Exercise 3's 30 days, roughly).
- **Sliding expiry** — every response re-sets the cookie with a
  fresh `Max-Age`, so it only dies after a period of *inactivity*.
  This API slides: each call re-rolls 60–300s and re-sets the
  cookie.

Sliding expiry is how "your session expires after 15 minutes of
inactivity" works: activity keeps pushing the deadline out. The
random lifetime here is a teaching device — it makes you *watch*
the `expires_in_seconds` field instead of assuming a fixed value,
the same way real systems vary timeouts by risk and context.

Important: expiry is enforced by the client. A modified client
can keep an expired cookie forever — which is why real session
expiry is *also* checked on the server (Exercise 8).

## Real-world scenario

Banking sites log you out after inactivity; "remember me for 30
days" is a long sliding window; a one-time "your cart is reserved
for 10 minutes" countdown. DevOps angle: when users report "I keep
getting logged out", the suspects are exactly these knobs —
cookie `Max-Age`, sliding vs absolute, and server-side session
lifetime disagreeing with the cookie's.

## The exercise

1. Call the API. **Checkpoint:** `visits: 1` and an
   `expires_in_seconds` between 60 and 300. Note the number.
2. Call it again immediately, a few times. **Checkpoint:** the
   count climbs and `expires_in_seconds` is *different* each time
   — the lifetime is re-rolled and the deadline slides.
3. Find the cookie in DevTools and watch its **Expires** column.
   **Checkpoint:** the expiry timestamp matches `expires_at` from
   the response.
4. Now wait — do nothing for longer than the last
   `expires_in_seconds` (pick a call where it rolled low, or just
   wait ~5 minutes max). Then call again. **Checkpoint:** the
   count is back to 1. The browser deleted the cookie while you
   waited; the server never knew you left.
5. Compare with Exercise 3: call `/cookies/counter` and confirm
   its 30-day count is untouched. Two cookies, two lifetimes,
   independent.

## Three ways to do it

### Browser

Open `http://localhost:5000/cookies/counter-expiring`, refresh to
climb, and keep DevTools → Application → Cookies open beside it:
the `visits_short` expiry updates on every refresh. For step 4,
watch the cookie *disappear* from the list when its time runs
out, then refresh.

### curl

```bash
curl -b jar.txt -c jar.txt http://localhost:5000/cookies/counter-expiring
cat jar.txt   # the jar records the expiry timestamp
```

curl's jar also honors expiry: after the lifetime passes, the
next `-b jar.txt` call sends no `visits_short` cookie.

### Postman

Send repeatedly and watch `expires_in_seconds` change; the cookie
jar shows the expiry. Postman also drops expired cookies, so step
4 works — but you cannot watch the moment of deletion as clearly
as in DevTools.

## Best way: Browser

Expiry is a *visual, time-based* behavior, and the browser's
cookie panel shows the countdown and the deletion live. curl's
jar file is a good second view (the expiry is a readable
timestamp). Postman works but hides the interesting part.

## Check yourself

- Is this cookie's expiry sliding or absolute? What single
  observation proves it?
- The browser deleted the cookie. Did Panda do anything at that
  moment? How would Panda know the session ended?
- A bank wants "log out after 10 minutes idle, but never stay
  logged in more than 8 hours total". Which combination of
  sliding and absolute expiry achieves that?
