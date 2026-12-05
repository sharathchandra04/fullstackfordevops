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

Echo services (like httpbin.org) are standard tools: testing that
a webhook sender really sends what it claims, verifying a proxy
forwards headers correctly, checking what a mobile app puts on the
wire, or confirming a load balancer adds `X-Forwarded-For` so the
app sees the real client IP instead of the balancer's. DevOps
engineers reach for an echo endpoint whenever two systems disagree
about what was sent.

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

## Check yourself

- Your JSON body came back as raw text in step 4. What single
  header decides whether the server parses it?
- Send a request with a cookie: `curl -H "Cookie: flavor=banana"
  http://localhost:5000/echo`. Where does it appear — headers,
  cookies, or both?
- Why would a server behind a load balancer care about
  `X-Forwarded-For`? What breaks if it trusts that header from
  anyone?
