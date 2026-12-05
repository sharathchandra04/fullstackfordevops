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

Public APIs are everywhere: weather services, currency rates,
public transit schedules, health-check endpoints that load
balancers ping every few seconds (`GET /health` → `200 OK`). A
DevOps engineer checks "is the service up?" with exactly this kind
of call — if `/public-api` answers, the process is alive, the port
is open, and routing works. When a deployment breaks, this is the
first call you make to separate "server down" from "auth broken".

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

## Check yourself

- What status code means "the server answered but the path is
  wrong"? What would you see if Panda were not running at all?
- Why would a health-check endpoint be public, while a profile
  endpoint (Exercise 14) must not be?
- Try `curl -i -X POST http://localhost:5000/public-api` — the
  path exists but the method is wrong. What status do you get?
  (It is `405` — Method Not Allowed. Paths and methods are
  separate things.)
