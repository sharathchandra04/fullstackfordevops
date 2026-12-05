# Exercise 3 — The visit counter cookie

**API:** `GET /cookies/counter`
**You will learn:** why HTTP needs cookies, how `Set-Cookie` and
`Cookie` headers work, and how a server remembers you without
storing anything itself.

## What this API does

Every call reads your `visits` cookie, adds 1, and sends the new
value back with `Set-Cookie`. First visit: `visits=1`. Refresh:
`visits=2`, then 3, and so on. The cookie lives for 30 days
(`Max-Age`). If the cookie value is garbage (say you edited it to
`banana`), the counter restarts at 1 and the response flags
`cookie_was_invalid: true`.

Notice what the server stores: **nothing**. The count lives in
your browser. Panda just reads, increments, and hands it back.

## The theory

HTTP is **stateless**: each request arrives with no memory of the
previous one. The server cannot tell your second visit from a
stranger's first — unless the client carries a note back.

A **cookie** is that note. The server writes it with a response
header:

```
Set-Cookie: visits=2; Max-Age=2592000; Path=/
```

The browser stores it and automatically attaches it to later
requests to the same site:

```
Cookie: visits=2
```

Key properties: cookies belong to a domain and path; `Max-Age`
sets how long the browser keeps them (no `Max-Age` = deleted when
the browser closes); the server can only *ask* — the client
decides whether to store and send them. And because the value
lives on the client, the client can tamper with it — which is why
Panda validates the number and restarts on garbage. Never trust a
cookie value blindly.

## Real-world scenario

The humble counter cookie is the ancestor of half the web's
memory:

**Returning-visitor recognition.** Analytics and marketing
tools drop a cookie on first visit and count "new vs returning"
users from it. "Welcome back" banners, recently-viewed items,
and "you've read 3 free articles this month" paywalls are this
counter wearing different clothes — the paywall version is a
counter cookie with a limit, which is why clearing cookies
historically reset article meters.

**A/B testing and personalization.** Experiment frameworks
assign you to variant A or B and store the assignment in a
cookie so you see a consistent version across pages. Language,
currency, and theme preferences persist the same way — small,
non-sensitive, client-carried state.

**Client-side carts.** Early e-commerce (and some modern
lightweight stores) kept the cart itself in a cookie. It works
until it doesn't: cookies cap around 4KB, and a cart in a
cookie is a cart the user can edit. The industry's famous
cautionary tales — prices stored in cookies or hidden form
fields, edited to $0.01 at checkout — are why money state moved
server-side (Exercise 7) and why every cookie value must be
treated as hostile input.

**The DevOps angle.** Cookie behavior differs across browsers,
subdomains, and privacy modes, and "works in Chrome, broken in
Safari" bugs often trace to cookie attributes (`SameSite`,
`Secure`, path, domain). When a stateful feature misbehaves for
some users, the cookie jar is suspect number one — which is why
learning to inspect it (this exercise) is a frontline skill.

## The exercise

1. Call the API once. **Checkpoint:** `"visits": 1`,
   `"cookie_received": false`.
2. Call it three more times. **Checkpoint:** the count climbs
   2 → 3 → 4, and `cookie_received` is now `true`.
3. Find the cookie in your tool (browser: DevTools →
   Application → Cookies → `http://localhost:5000`). **Checkpoint:**
   you can see `visits` with its value and expiry date ~30 days
   out.
4. Edit the cookie's value to `banana` and call again.
   **Checkpoint:** count restarts at 1, `cookie_was_invalid: true`.
   The server defended itself against your tampering.
5. Delete the cookie and call again. **Checkpoint:** `visits: 1`,
   `cookie_received: false` — as far as the server knows, you are
   a brand-new visitor. Delete the note, lose the memory.

## Three ways to do it

### Browser

Open `http://localhost:5000/cookies/counter` and refresh to watch
the count climb. DevTools → Application → Cookies shows the
`visits` cookie; double-click its value to edit it (step 4),
right-click → Delete (step 5). The Network tab shows the
`Set-Cookie` response header and the `Cookie` request header.

### curl

curl needs a **cookie jar** — a file where it saves and re-sends
cookies like a browser:

```bash
curl -c jar.txt http://localhost:5000/cookies/counter   # saves the cookie
curl -b jar.txt -c jar.txt http://localhost:5000/cookies/counter  # sends + saves
cat jar.txt   # read the jar: name, value, expiry
```

Without `-b`, every call is visit 1 — curl forgets, exactly like a
browser with cookies disabled. To tamper: `curl -H "Cookie:
visits=banana" http://localhost:5000/cookies/counter`.

### Postman

Send the GET request repeatedly; Postman's cookie jar (the
**Cookies** link under the URL bar) stores `visits` between
sends. Open the jar to inspect or edit the value for steps 4–5.

## Best way: Browser

The browser is the best tool for cookie exercises, full stop: the
cookie store is visible, editable, and deletable in DevTools, and
refreshing is the most natural "call again" there is. curl's jar
file is the best *second* view — it shows the cookie as plain text
and proves the mechanism is just headers. Do the browser first,
then peek at `jar.txt` once.

## Check yourself — break it and see

1. **Forge a huge count.** Edit the cookie to `visits=999999`
   (DevTools, or `curl -H "Cookie: visits=999999"`).
   *Hint:* watch the response.
   *Notice:* Panda accepts it and answers 1000000. The server
   validated the *shape* (a non-negative number) but cannot
   validate the *truth* — the count lives with the client. This
   is why prices, balances, and permissions never live in
   cookies.
2. **Feed it edge cases.** Try `visits=-5`, `visits=3.5`,
   `visits=` (empty), `visits=007`.
   *Hint:* predict each result before calling: invalid-restart
   or accepted?
   *Notice:* negative and non-integer restart at 1 with
   `cookie_was_invalid`; `007` parses as 7. Validation rules are
   visible in behavior — probe them like an attacker would.
3. **Two identities.** Use two cookie jars (`-c jar1 -b jar1`
   and `-c jar2 -b jar2`) alternately.
   *Hint:* keep both counts climbing independently.
   *Notice:* the server has no idea these are the same human.
   Identity, to a cookie counter, is "whoever presents the
   jar" — the root of both personalization and cookie theft.
4. **Restart the server mid-count.** Note your count, restart
   Panda, call again.
   *Hint:* does the count survive?
   *Notice:* yes — the state was never on the server. Compare
   with Exercise 7's sessions, where a restart with a deleted
   file kills every session. Where state lives decides what
   survives.
5. **Break the path.** In DevTools, note the cookie's Path is
   `/`. Now send the cookie manually only to `/cookies/counter`
   vs `/echo`.
   *Hint:* use `/echo` to see when the cookie is attached.
   *Notice:* browsers attach cookies by domain+path rules, not
   by which API "owns" them. Path mismatches are a classic
   reason a cookie "randomly" stops being sent.

**Think it through**

- A news site meters free articles with a counter cookie. A
  reader clears cookies and reads forever. What design change
  fixes the business problem, and what does it cost? *Hint:*
  move the count somewhere the reader can't edit — what must
  the reader then have?
- Why does Panda restart on `banana` instead of returning an
  error? When is silent repair right, and when must a server
  reject loudly? *Hint:* think about who benefits from each.
- The cookie lasts 30 days. What happens on day 31, and who
  performs that deletion? *Hint:* Exercise 4 goes deeper.
