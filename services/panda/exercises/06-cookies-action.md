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

Cookie deletion happens at logout (clearing the session cookie),
when a user withdraws consent (clearing tracking cookies), when
preferences reset, and when a site migrates cookie names. The
`Max-Age=0` trick is also a classic debugging trap: a deletion
that silently fails because the path doesn't match the path the
cookie was set with — the browser keeps the original and the
"deleted" cookie mysteriously returns.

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

## Check yourself

- The server "deleted" your cookie. What did it actually send,
  and who performed the deletion?
- Your delete call removed the `visits` cookie from Exercise 3.
  What happens on your next `/cookies/counter` call, and why?
- A logout button only deletes the cookie but the server-side
  session still exists. If an attacker saved the old cookie
  value, are they still logged in? (Exercise 8 revisits this.)
