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

Classic web sessions power shopping carts, multi-step forms, and
logged-in state in server-rendered apps (Django, Rails, PHP all
ship this pattern). The file here stands in for what production
uses: a database table or Redis, where each session is a record
with an ID, data, and expiry. A DevOps engineer sizing session
storage, or debugging "users randomly logged out", is working
with exactly these moving parts: ID generation, storage, expiry,
and the cookie that carries the ID.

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

## Check yourself

- What exactly does your cookie contain — your data, or something
  else? Why is that safer than Exercise 3's counter cookie?
- Panda's IDs have 10,000 possibilities. An attacker guesses IDs
  at 100/second. How long to try them all? What does that tell
  you about real session ID length?
- You created two sessions; your cookie holds only the second
  ID. What happens to the first session, and when?
