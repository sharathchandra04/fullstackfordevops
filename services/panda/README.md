# Panda 🐼

The first microservice in the **fullstackfordevops** cluster. Panda is a
Flask service built one API at a time so DevOps learners can execute each
API and see exactly how a web server behaves — requests, responses,
cookies, tokens, and JWTs.

## APIs

| # | API | Auth | What it teaches |
|---|---|---|---|
| 1 | `GET /public-api` | none — public | A public API answers every caller the same way; no token, no cookie, no login |
| 2 | `/echo` (GET/POST/PUT/PATCH/DELETE) | none — public | Exactly what the server receives: method, query, headers, cookies, body, client IP |

### API #1: `GET /public-api`

```bash
curl http://localhost:5000/public-api
```

```json
{
  "message": "Hi, I'm a public API. You can call me without any authentication.",
  "service": "panda",
  "endpoint": "/public-api",
  "authentication_required": false
}
```

Try it with `curl -v` and notice: no `Authorization` header is sent, no
cookie is set, and the response is identical for every caller. That
sameness *is* the lesson — later APIs (protected, cookie, and token APIs)
will contrast with this one.

### API #2: `/echo`

The server reflects your request back as JSON — method, path, query
parameters, headers, cookies, body, client IP, and `X-Forwarded-For`:

```bash
curl "http://localhost:5000/echo?animal=panda" -H "X-Custom: hello" -b "visitor=abc123"
curl -X POST http://localhost:5000/echo -H "Content-Type: application/json" -d '{"flavor":"bamboo"}'
```

Change one thing at a time — method, a header, a cookie, the body — and
watch the reflection change. This is how you learn what a web server
actually receives, including how proxies alter the picture
(`forwarded_for` vs `client_ip`).

## Run it

Local (Python 3.12+):

```bash
cd services/panda
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
flask --app wsgi run --port 5000
```

Docker:

```bash
docker build -t panda services/panda
docker run --rm -p 5000:5000 panda
```

Tests:

```bash
pip install pytest
python -m pytest tests -q
```

## Layout

- `app/__init__.py` — app factory (`create_app`), JSON error handlers
- `app/config.py` — configuration from environment variables
- `app/public.py` — public (unauthenticated) APIs, one blueprint
- `app/echo.py` — the `/echo` reflection API
- `wsgi.py` — entry point for gunicorn / flask run
- `tests/` — pytest suite
- `docs/code-flow.txt` — plain-language walkthrough of the code

New APIs land one at a time, each with tests and a row in the table above.
