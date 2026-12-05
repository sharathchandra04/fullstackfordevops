# Exercise 7 — Create a server-side session

**API:** `GET /sessions/create?data=<text>`
**You will learn:** the session pattern — data on the server, an
opaque ID in a cookie — and why it exists.

## What this API does

You send data (e.g. `?data=hello`); Panda stores it in a file
(`cookie_sessions.txt`) under a randomly generated session ID
like `cat42` (an animal name + a number 1–100), and returns that
ID to you as a `session_id` cookie. The file line looks like:

```
cat42,hello,2026-12-04T23:30:00+00:00
```

(session ID, your data, expiry time — 10 minutes from creation.)
Your data itself never travels back to you in a cookie; only the
ID does.

## The theory

Cookie exercises 3–6 kept state *on the client*. That fails when
state is sensitive (a user could edit it), large (cookies cap
around 4KB), or must be revocable (logout). The **session**
pattern fixes all three:

1. The server stores the real data, keyed by a random ID.
2. The client carries only the ID — an **opaque** pointer that
   means nothing by itself.
3. On each request, the server looks the ID up and recovers the
   data.

The ID must be unguessable enough that strangers can't enumerate
other people's sessions. Panda's animal IDs have only 10,000
possibilities (100 animals × 100 numbers), so creation redraws on
collision — and the small space is itself a lesson: real session
IDs are long random strings (Exercise 10 uses UUIDs) precisely
because 10,000 guesses is nothing to an attacker. The expiry
field is the other half of the design: sessions are temporary by
default, and the server — not the browser — decides when they
die.

## Real-world scenario

Server-side sessions are the classic web architecture, still
running a large share of the internet:

**Carts, wizards, and logged-in state.** Django, Rails,
Laravel, and PHP frameworks ship session support built-in:
data in a database or Redis, ID in a cookie — this exercise's
exact shape, with `cookie_sessions.txt` standing in for the
store. Multi-step checkouts, form wizards, and "recently
viewed" state all ride on it.

**Why not just cookies?** Because client-carried state can be
edited (Exercise 3's forged counter), is size-capped (~4KB),
and cannot be revoked. Server-side state fixes all three: the
client holds an unguessable pointer; the server holds truth.
The price is storage and lookup on every request — which is
why production session stores are Redis (fast, expiring keys
built in) rather than text files.

**Session fixation and ID entropy.** If an attacker can fix a
victim's session ID to a known value before login, they can
ride the authenticated session after. Defenses: regenerate the
ID at login, and make IDs unguessable. Panda's 10,000-ID space
is deliberately weak for teaching — the check-yourself section
has you brute-force it, which is the fastest way to feel why
real IDs are 128+ bits of randomness.

**Scaling shape.** Sessions create a DevOps fork: sticky
sessions (route a user to one server — simple, fragile) vs a
shared store (any server can serve anyone — the production
answer). "Users randomly logged out behind the load balancer"
is the sticky-session failure announcing itself; Exercise 8's
`404` is its fingerprint.

## The exercise

1. Call `/sessions/create?data=hello%20panda`.
   **Checkpoint:** the response shows a session ID like `wolf84`,
   and a `Set-Cookie: session_id=...` header.
2. Open `cookie_sessions.txt` in the `services/panda/` folder.
   **Checkpoint:** one line: your ID, your data, an expiry ~10
   minutes ahead. You can read the server's memory directly.
3. Create a second session with different data.
   **Checkpoint:** a different ID, a second line in the file, and
   your cookie now holds the *new* ID (the old session still
   exists in the file — orphaned until it expires).
4. Try data with commas: `?data=a,b,c`.
   **Checkpoint:** it works — the file format splits on the first
   and last comma, so commas inside data survive.
5. Call without `data`, and with a newline in it (`%0A`).
   **Checkpoint:** both get `400`. The file is one line per
   session, so newlines are rejected rather than corrupting the
   format.

## Three ways to do it

### curl

```bash
curl -i -c jar.txt "http://localhost:5000/sessions/create?data=hello%20panda"
cat cookie_sessions.txt    # in services/panda/ — see your session line
curl -i -c jar.txt "http://localhost:5000/sessions/create?data=a,b,c"
```

`-i` shows the raw `Set-Cookie` header; `-c` saves it to the jar
for Exercise 8.

### Browser

Visit the URL; DevTools → Application → Cookies shows
`session_id` (value like `cat42`), and the Network tab shows the
`Set-Cookie` header. Then open `cookie_sessions.txt` in a text
editor to see the server side.

### Postman

Send the GET with `data` in the Params tab; the response shows
the session ID, and Postman's cookie jar stores `session_id`
automatically. Inspect the file on disk for step 2.

## Best way: curl

This exercise has two sides — the `Set-Cookie` header leaving the
server and the line landing in `cookie_sessions.txt` — and curl
plus a terminal keeps both in view at once (`-i` for the header,
`cat` for the file). The browser shows the cookie well but hides
the server's file. Use curl here; Exercise 8 flips the
recommendation.

## Check yourself — break it and see

1. **Brute-force the ID space.** Create a session, then write
   a loop trying `session_id` values (`cat1`…`cat100`, then
   other animals) against `/sessions/data` until one returns
   `200`.
   *Hint:* `for a in cat dog wolf; do for n in $(seq 1 100);
   do curl -s -H "Cookie: session_id=$a$n" ...; done; done` —
   check the status code, stop at the hit.
   *Notice:* you found a stranger's session by guessing. 10,000
   possibilities is minutes of work. This is why real session
   IDs look like Exercise 10's UUIDs.
2. **Collide on purpose.** Create sessions in a loop (30+)
   and count lines vs distinct IDs in `cookie_sessions.txt`.
   *Hint:* `cut -d, -f1 cookie_sessions.txt | sort | uniq -d`.
   *Notice:* no duplicates — the redraw loop works. With 10,000
   IDs, collisions would be common without it (birthday
   paradox: ~120 draws for a likely collision).
3. **Corrupt the file.** Edit a line: delete its expiry field,
   or mangle the ID. Then call `/sessions/data` with that
   cookie.
   *Hint:* watch the status code.
   *Notice:* malformed lines are skipped, so your session
   becomes `404 not_found`. The parser's tolerance decides
   whether corruption is a shrug or a crash — check
   `_parse_line` in `app/sessions.py` after observing.
4. **Forge data directly.** Edit your line's data field in the
   file to something else, then read it back via the API.
   *Hint:* no restart needed — the file is read per request.
   *Notice:* the API returns your edited data. Whoever can
   write the store owns every session — file permissions and
   store access control are session security.
5. **Stress the format.** Create sessions with data containing
   pipes (`a|b`), unicode (`héllo 🐼`), leading/trailing
   spaces, and 5,000 characters.
   *Hint:* read the file after each; then read back via
   Exercise 8.
   *Notice:* what survives round-trip and what doesn't. Text
   formats have edges; production stores (JSON in Redis) exist
   partly to avoid them.

**Think it through**

- Your brute force found a session. Which single change makes
  it infeasible, and what does it cost? *Hint:* compare ID
  spaces: 10,000 vs 2¹²².
- Two servers share users but not the session file. A user's
  second request lands on server B. What status does
  Exercise 8 return, and what are the two production fixes?
- Session fixation: an attacker sets your `session_id` cookie
  to `cat42` *before* you log in (imagine a login existed).
  Why is regenerating the ID at login the defense?
