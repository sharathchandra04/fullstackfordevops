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

"Welcome back, you've visited 5 times", a shopping cart that
survives page reloads, a language preference, a dismissed banner
that stays dismissed — all cookies. Analytics tools count
returning visitors this way. The pattern to recognize: **small,
non-sensitive state that the client carries**. The moment the data
matters (money, identity), the server keeps its own copy and the
cookie holds only an ID — that is Exercise 7.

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

## Check yourself

- Where does the visit count live — server or client? What
  happens to the count if Panda restarts? (Nothing: try it.)
- A user edits their cookie to `visits=999999`. Does Panda accept
  it? Should it? What kind of data must never be trusted from a
  cookie?
- What is the difference between a cookie with `Max-Age` and one
  without?
