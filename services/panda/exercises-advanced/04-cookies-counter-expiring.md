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

Expiring cookies run the web's sense of "recently":

**Idle timeouts.** Banking and healthcare portals log you out
after minutes of inactivity — a sliding window exactly like
this cookie's: every action pushes the deadline out, silence
lets it lapse. The random 1–5 minute draw here stands in for
risk-based policies: a bank might allow 5 idle minutes, a
reading app 30 days.

**Reservation windows.** "We've held these seats for 10
minutes" is an expiring-cookie countdown (often paired with a
server-side hold). Cart reservations, checkout timers, and
one-time-code windows all share the shape: state that must
self-destruct on schedule.

**Remember-me tiers.** "Remember me" checkboxes are lifetime
choices: session cookie (dies with the browser), 30-day cookie,
or sliding refresh. Product decisions about convenience vs
security are, mechanically, `Max-Age` decisions — and support
tickets about "I keep getting logged out" are usually a
mismatch between the cookie's lifetime, the server session's
lifetime, and the user's expectation. A DevOps engineer
diagnosing that ticket compares exactly the three numbers this
exercise makes visible.

**Absolute caps.** Mature systems combine both: sliding expiry
for idle time *plus* an absolute ceiling ("never stay logged in
more than 8 hours"). Sliding alone lets an active session live
forever; absolute alone logs out active users mid-task. The
combination is the production answer, and this exercise's pure
sliding window is half of it.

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

## Check yourself — break it and see

1. **Outlive the deadline.** Call until `expires_in_seconds`
   rolls low (under ~90), then wait past it without calling.
   *Hint:* keep DevTools' cookie panel open and watch
   `visits_short` vanish on its own.
   *Notice:* the browser deleted it; Panda did nothing and
   knows nothing. Your next call starts at 1.
2. **Never let it die.** Refresh every 20–30 seconds for a few
   minutes.
   *Hint:* track the count and the re-rolled lifetimes.
   *Notice:* the count climbs indefinitely — sliding expiry
   rewards activity. This is "session stays alive while you
   work" in miniature.
3. **Resurrect a dead cookie.** While the cookie is alive, copy
   its value (e.g. `visits_short=7`). Wait for expiry, confirm
   the count reset — then replay the old value manually:
   `curl -H "Cookie: visits_short=7"
   http://localhost:5000/cookies/counter-expiring`.
   *Hint:* predict the response before you send it.
   *Notice:* the count continues at 8. The server cannot tell
   your replayed cookie from a live one — expiry was enforced
   only by the browser. Client-side enforcement is a courtesy,
   not a control. (Exercise 8 shows the server-side fix.)
4. **Race two tabs.** Open the API in two browser tabs and
   refresh alternately.
   *Hint:* both tabs share one cookie jar.
   *Notice:* the count is shared and climbs with either tab —
   cookies belong to the browser profile, not the tab. Real
   "two tabs, one session" bugs start here.
5. **Compare the two counters.** Build up `/cookies/counter`
   (30-day) and this one, then wait for this one to expire.
   *Hint:* call both after the wait.
   *Notice:* independent lifetimes, independent fates. Cookie
   name + path define identity; expiry is per-cookie.

**Think it through**

- Design the bank policy: "log out after 10 idle minutes, but
  never stay logged in over 8 hours." Which parts are sliding,
  which absolute, and where must each be enforced to be
  trustworthy? *Hint:* experiment 3 showed why the browser
  alone can't be trusted.
- A user reports "the site logs me out every few minutes even
  while I'm clicking". List three mechanical causes. *Hint:*
  think lifetimes disagreeing, cookies not being re-set, and
  clock/path issues.
- Why might a system *randomize* a lifetime or timeout in
  production? *Hint:* think about thundering herds and retry
  storms, not just security.
