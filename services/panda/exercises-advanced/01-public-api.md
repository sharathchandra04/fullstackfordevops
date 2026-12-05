# Exercise 1 — Your first API call

**API:** `GET /public-api`
**You will learn:** what an HTTP request and response are, what
JSON is, and what "public" (no authentication) means.

## What this API does

`GET /public-api` answers anyone — no login, no token, no cookie —
with a JSON greeting:

```json
{
  "service": "panda",
  "endpoint": "/public-api",
  "message": "Hi, I'm a public API. You can call me without any authentication.",
  "authentication_required": false
}
```

It is the simplest possible web API: you ask, the server answers,
nobody checks who you are.

## The theory

Every web interaction is an **HTTP request** and an **HTTP
response**. A request has a *method* (here `GET` — "give me
something"), a *path* (`/public-api`), and optionally headers and
a body. The response has a *status code* (`200` means OK) and a
body — here **JSON**, the text format APIs use to exchange data:
keys and values in curly braces, readable by humans and machines.

"Public" means the server performs no **authentication** — it does
not ask who you are. That is a deliberate choice for some data
(weather, public documentation) and a security hole for other data
(your bank balance). The rest of Panda's exercises are about the
machines servers use when "anyone" is *not* good enough.

## Real-world scenario

Public, unauthenticated GET endpoints are load-bearing
infrastructure, and a DevOps engineer meets them daily:

**Health checks.** Every load balancer, Kubernetes probe, and
uptime monitor in the world asks some version of "are you
alive?" — `GET /healthz` → `200 OK`. Kubernetes uses two
flavors: a *liveness* probe (fail it and the container is
restarted) and a *readiness* probe (fail it and the pod stops
receiving traffic). Both are public by design: the checker has
no user account. If a health endpoint accidentally required
authentication, the platform would kill healthy pods in a loop —
a real and common outage pattern.

**Public data APIs.** Weather, exchange rates, transit
schedules, holiday calendars, package-registry metadata (npm,
PyPI) — data whose value comes from being open. These are
usually cached aggressively at CDNs because the answer is the
same for everyone: a public response can be served from the edge
without touching the origin, which is why public APIs scale so
cheaply.

**Deployment smoke tests.** After every deploy, a pipeline
typically calls a public endpoint and asserts `200` before
shifting traffic. This one call separates failure classes:
connection refused (process down / wrong port), `404` (routing
or version mismatch), `500` (app crashing), `200` with wrong
body (stale build). The first diagnostic question in any
incident — "does it answer at all?" — is this exercise.

**The risk side.** Public means anyone can call it, including
bots. Real public APIs add rate limiting, caching headers, and
abuse controls, and they are careful about what the response
reveals: a public endpoint that leaks version numbers or stack
traces is free reconnaissance for attackers. "Public" is a
design decision with a threat model, not a default.

## The exercise

1. Call the API. **Checkpoint:** you see the JSON greeting with
   `"authentication_required": false`.
2. Call it again. **Checkpoint:** the response is identical — a
   public, stateless answer does not change between calls.
3. Call a path that does not exist, e.g. `/no-such-thing`.
   **Checkpoint:** you get `404` with a JSON error — the server
   answered, it just has no such API. Notice the difference
   between "server unreachable" (no answer at all) and "404"
   (server fine, path wrong).
4. Look at the status code of the successful call: `200`.

## Three ways to do it

### Browser

Type `http://localhost:5000/public-api` in the address bar and
press Enter. The JSON appears as text. For step 3, change the URL
to `http://localhost:5000/no-such-thing`. To see the status code,
open DevTools (F12) → Network tab → reload → click the request.

### curl

```bash
curl http://localhost:5000/public-api
curl -i http://localhost:5000/public-api        # -i also shows status + headers
curl -i http://localhost:5000/no-such-thing     # watch the 404
```

### Postman

Create a request: method `GET`, URL
`http://localhost:5000/public-api`, click **Send**. The status
(`200 OK`) and the JSON body appear in the response pane.

## Best way: Browser

For this exercise the browser wins: zero setup, and the whole
lesson is "type a URL, get JSON back". curl's `-i` is a close
second and better for seeing the status line — try it once. Postman
works but is heavy machinery for one GET; save it for exercises
where requests chain together.

## Check yourself — break it and see

Panda is a local demo: nothing here can hurt anything. Break
things on purpose; each experiment below has a hint and tells
you what to notice.

1. **Kill the server, then call.** Stop Panda (Ctrl+C in its
   terminal) and call `/public-api` again.
   *Hint:* compare what curl prints now vs the `404` from a
   wrong path earlier.
   *Notice:* "connection refused" means *nothing answered*;
   `404` means the server is fine and the path is wrong. These
   are different incidents with different fixes. Restart Panda
   when done.
2. **Wrong method.** `curl -i -X POST
   http://localhost:5000/public-api`, then try `-X DELETE`.
   *Hint:* read the status line and the JSON error body.
   *Notice:* `405 Method Not Allowed` — the path exists, the
   verb doesn't. Paths and methods are separate axes of routing.
3. **Invent query parameters.** Call
   `/public-api?admin=true&debug=1`.
   *Hint:* compare the response with the plain call.
   *Notice:* identical. The API ignores input it doesn't define —
   a small preview of why "adding `?admin=true`" doesn't hack
   real APIs either.
4. **Two clients, same answer.** Call from the browser and from
   curl back to back.
   *Hint:* diff the two responses.
   *Notice:* byte-identical, no state, no identity. Stateless
   public answers are what CDNs cache — this is why public APIs
   scale.
5. **Read the raw exchange.** `curl -v
   http://localhost:5000/public-api`.
   *Hint:* lines starting with `>` are what you sent, `<` what
   came back.
   *Notice:* the request line, the `Host` header curl added for
   you, the status line, `Content-Type: application/json`. This
   verbose view is your X-ray for every later exercise.

**Think it through**

- A health endpoint returns `200` but the app's database is
  down. Should the probe pass or fail? *Hint:* liveness ("restart
  me") and readiness ("stop sending traffic") want different
  answers — which one should check the database?
- Why can a CDN cache this response for everyone, but not
  Exercise 14's profile response? *Hint:* what differs between
  callers?
- Your deploy smoke test gets `404` on `/public-api` but the
  process is running. List three causes. *Hint:* think routes,
  versions, and which port the test actually hit.
