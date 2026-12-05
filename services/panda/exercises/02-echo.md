# Exercise 2 — See your own request

**API:** `/echo` (GET, POST, PUT, PATCH, DELETE)
**You will learn:** the anatomy of an HTTP request — method, path,
query string, headers, cookies, and body — by watching the server
reflect your exact request back at you.

## What this API does

`/echo` returns everything it received, as JSON: the method, the
path, the query parameters, all headers, all cookies, the body
(parsed as JSON or form data when possible, raw text otherwise),
your IP address, and the `X-Forwarded-For` header if a proxy added
one. Nothing is stored; it is a mirror.

## The theory

An HTTP request is more than a URL. It is:

```
POST /echo?source=exercise HTTP/1.1     <- method, path, query string
Host: localhost:5000                    <- headers (key: value)
Content-Type: application/json
Cookie: visits=3

{"hello": "panda"}                      <- body
```

- **Method** — the verb: GET (read), POST (create/send), PUT and
  PATCH (update), DELETE (remove).
- **Query string** — `?key=value&key2=value2` after the path;
  small inputs travel here.
- **Headers** — metadata: content type, authorization, cookies,
  the client's identity (`User-Agent`).
- **Body** — the payload, for POST/PUT/PATCH. `Content-Type`
  tells the server how to read it (JSON, form fields, raw text).

Most "the API didn't work" mysteries are visible in this mirror:
the header you forgot, the body sent as form data instead of JSON,
the query parameter with a typo. Learning to inspect your own
request is a core debugging skill.

## Real-world scenario

An echo endpoint is the API world's mirror, and mirrors are
debugging instruments:

**Webhook debugging.** Stripe, GitHub, and Twilio send webhooks
(HTTP callbacks) to your server. When "the webhook isn't
arriving" or "the payload looks wrong", engineers point the
sender at an echo service (httpbin.org, webhook.site) and read
exactly what was sent — headers, signature, body — instead of
guessing. Half of all integration bugs die at this step: the
sender was sending form data while the receiver parsed JSON, or
the signature header had a different name than expected.

**Proxy and load-balancer verification.** In production your
app rarely sees the client directly; a load balancer or reverse
proxy (nginx, ALB, Cloudflare) sits in front. The app then sees
the *proxy's* IP as `client_ip`, and the real client only via
`X-Forwarded-For`. An echo call through the full chain proves
which headers survive, which are added, and whether the app
will log the right IP. Misconfigured forwarding is a classic:
rate limiters ban the load balancer's IP (i.e., everyone), or
audit logs record the proxy for every user.

**Client and SDK debugging.** A mobile app or SDK "sends JSON"
but the server rejects it. Echo shows the truth: maybe the
`Content-Type` is `text/plain`, maybe the body is double-encoded
JSON (a string containing JSON), maybe an auth header is
missing. Teams also use echo endpoints in contract tests: send
the documented request, assert the reflection matches the spec.

**The cautionary side.** Echo endpoints reflect *everything*,
including `Authorization` headers. That is why you never point
a production client with real credentials at a third-party echo
service, and why echo/debug endpoints must not ship enabled in
production builds — they are a gift to attackers mapping your
traffic.

## The exercise

1. Send a plain GET with a query string:
   `/echo?city=bengaluru&lang=en`.
   **Checkpoint:** the response shows `"method": "GET"` and your
   two query parameters.
2. Send a POST with a JSON body `{"name": "panda", "legs": 4}`.
   **Checkpoint:** the body comes back parsed as JSON, and the
   `Content-Type` header shows `application/json`.
3. Send a POST with a custom header `X-Exercise: two`.
   **Checkpoint:** your header appears in the reflected headers.
4. Send the same JSON body *without* the JSON content type (send
   it as plain text). **Checkpoint:** the body now comes back as
   raw text, not parsed JSON — the server only parses what the
   `Content-Type` declares.
5. Try PUT and DELETE. **Checkpoint:** the method field changes;
   everything else works the same.

## Three ways to do it

### curl

```bash
curl "http://localhost:5000/echo?city=bengaluru&lang=en"
curl -X POST -H "Content-Type: application/json" \
  -d '{"name": "panda", "legs": 4}' http://localhost:5000/echo
curl -X POST -H "X-Exercise: two" http://localhost:5000/echo
curl -X POST -H "Content-Type: text/plain" \
  -d '{"name": "panda"}' http://localhost:5000/echo
curl -X DELETE http://localhost:5000/echo
```

### Postman

Set the method dropdown, add query parameters in the **Params**
tab, headers in the **Headers** tab, and the JSON in **Body → raw
→ JSON**. Send each variant and compare the reflected JSON.

### Browser

The address bar can only do step 1 (a GET with a query string).
It cannot set methods, headers, or bodies. DevTools' Network tab
does show what the browser itself sends — open it, reload
`/echo`, and read the request headers your browser chose for you.

## Best way: curl

curl wins here because the exercise is about *precise control*:
each command changes exactly one thing (method, header, content
type) and the mirror shows the effect. Postman is a good second —
its tabs make the request parts visual. The browser is the wrong
tool for crafting requests; use it only to observe its own.

## Check yourself — break it and see

1. **Lie about the content type.** Send valid JSON with
   `Content-Type: text/plain`, then the same bytes with
   `application/json`.
   *Hint:* watch the `body` field change between raw text and
   parsed object.
   *Notice:* the server believes the header, not the bytes. Most
   "my JSON didn't parse" bugs are exactly this.
2. **Send broken JSON.** `-H "Content-Type: application/json"
   -d '{not json'`.
   *Hint:* see what `body` becomes.
   *Notice:* Panda falls back to raw text instead of crashing.
   Ask yourself what a stricter API should do — `400` is the
   usual production answer.
3. **Duplicate query parameters.** Call
   `/echo?a=1&a=2&a=3`.
   *Hint:* check `query_params`.
   *Notice:* only the first value survives (`dict(request.args)`
   keeps one). Real APIs that accept multi-value params must
   handle this deliberately — a subtle contract bug source.
4. **Forge a proxy header.** Send `-H "X-Forwarded-For:
   1.2.3.4"`.
   *Hint:* compare `client_ip` and `forwarded_for` in the
   response.
   *Notice:* the server happily reports your forged value.
   `X-Forwarded-For` is trustworthy only when *your* proxy sets
   it and strips client-supplied ones — trusting it blindly lets
   anyone spoof their IP in your logs and rate limiters.
5. **Send a cookie two ways.** `-H "Cookie: flavor=banana"`
   and then `-b` with a jar from Exercise 3.
   *Hint:* look at both `headers` and `cookies` in the response.
   *Notice:* the cookie appears in both — `cookies` is just the
   parsed view of the `Cookie` header. There is no separate
   cookie channel; it is headers all the way down.
6. **OPTIONS and HEAD.** `curl -i -X OPTIONS
   http://localhost:5000/echo` and `curl -I
   http://localhost:5000/echo`.
   *Hint:* neither is in the route's method list, yet both
   answer.
   *Notice:* Flask auto-handles OPTIONS (replying with an
   `Allow` header) and HEAD (headers of GET, no body). CORS
   preflight requests in browsers are OPTIONS calls — you will
   meet them in production logs.

**Think it through**

- Your API logs show every user's IP as the load balancer's.
  Using echo, how do you prove where the real IP is lost?
  *Hint:* call echo directly, then through the balancer, and
  compare `forwarded_for`.
- A client swears it sends `Authorization: Bearer ...` but your
  API returns 401. What does echo tell you that server logs
  might not? *Hint:* headers are often redacted in logs;
  reflection is not.
- Why must an echo endpoint never be enabled in production?
  *Hint:* what does it reflect back to an attacker, and what
  does that reveal about your clients?
