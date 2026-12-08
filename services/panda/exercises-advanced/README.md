# Panda exercises — advanced

This is the **advanced** version of the Panda exercises: the
same 17 APIs, but with elaborated real-world scenarios and
"break it and see" check-yourself experiments for learners who
have finished the basic exercises in
[`../exercises/`](../exercises/) and want to go deeper —
production failure modes, security angles, and hands-on
experiments that tamper, forge, expire, and revoke things on
purpose.

Do the basic exercises first. Come here when the basics feel
easy and you want to know how each mechanism behaves in
production — and how it breaks.

Each exercise file contains:

1. **What the API does** — the explanation.
2. **The theory** — the concept underneath it.
3. **Real-world scenario** — where and why this is used in
   production systems.
4. **The exercise** — the steps to perform, with checkpoints so
   you know it worked.
5. **Three ways to do it** — curl (terminal), Postman, and the
   browser, with the honest limits of each.
6. **Best way** — which tool to use for this exercise, and why.
7. **Check yourself — break it and see** — hands-on experiments
   that invite you to break things on purpose (tamper, forge,
   expire, revoke), each with a hint for how to do it and what
   to notice, followed by think-it-through questions with hints
   toward the answers.

## Before you start

Set up and run the Panda server first — the full step-by-step
guide (clone, virtual environment, install, run, verify,
Docker, troubleshooting) is in
[`../SETUP.md`](../SETUP.md). The short version, from the
repository root:

```bash
cd services/panda
pip install -r requirements.txt
python wsgi.py
```

Panda now answers at `http://localhost:5000`. Keep that terminal
open; do the exercises from another terminal, Postman, or your
browser. Some exercises ask you to look at files Panda creates
(`cookie_sessions.txt`, `token_sessions.txt`) in the
`services/panda/` folder — that is part of the lesson: you can see
exactly what the server stored.

## The three tools

- **Browser** — zero setup. Best when the lesson lives in cookies:
  DevTools → Application → Cookies shows every cookie, its value,
  and its expiry, and lets you edit or delete them. Weakness: a
  browser address bar can only send simple GET requests — no
  custom headers, no POST bodies.
- **curl** — the terminal workhorse. Full control over method,
  headers, body, and cookie jars (`-c` saves cookies, `-b` sends
  them), and `-i` shows the raw response headers. Best for seeing
  exactly what crossed the wire. Weakness: chaining (using one
  response in the next request) means copy-pasting.
- **Postman** — a GUI for APIs. Best when requests chain: log in,
  save the token, reuse it. The Authorization tab, body editor,
  and saved collections make multi-step flows comfortable.
  Weakness: it hides some raw detail that curl shows.

Each exercise recommends one — the recommendation is part of the
lesson, because choosing the right tool is a real DevOps skill.

## The exercises

| # | Exercise | API | Best tool |
|---|---|---|---|
| 1 | [Your first API call](01-public-api.md) | `GET /public-api` | Browser |
| 2 | [See your own request](02-echo.md) | `/echo` | curl |
| 3 | [The visit counter cookie](03-cookies-counter.md) | `GET /cookies/counter` | Browser |
| 4 | [Cookies that expire](04-cookies-counter-expiring.md) | `GET /cookies/counter-expiring` | Browser |
| 5 | [The cookie the server insists on](05-cookies-ensure-preference.md) | `GET /cookies/ensure-preference` | Browser |
| 6 | [Create and delete cookies](06-cookies-action.md) | `GET /cookies/action` | Browser |
| 7 | [Create a server-side session](07-sessions-create.md) | `GET /sessions/create` | curl |
| 8 | [Read your session back](08-sessions-data.md) | `GET /sessions/data` | Browser |
| 9 | [A token with nothing in it](09-tokens-generate.md) | `GET /tokens/generate` | curl |
| 10 | [Create a token session](10-token-sessions-create.md) | `GET /token-sessions/create` | Postman |
| 11 | [Token in the URL](11-token-sessions-data-by-url.md) | `GET /token-sessions/data-by-url` | Browser |
| 12 | [Token in the header](12-token-sessions-data-by-header.md) | `GET /token-sessions/data-by-header` | Postman |
| 13 | [Log in and get a JWT](13-auth-login.md) | `POST /auth/login` | Postman |
| 14 | [The protected profile](14-auth-profile.md) | `GET /auth/profile` | Postman |
| 15 | [Protected data behind a cookie session](15-protected-by-cookie-session.md) | `GET /protected/by-cookie-session` | Browser |
| 16 | [Protected data behind a UUID token](16-protected-by-uuid-token.md) | `GET /protected/by-uuid-token` | curl |
| 17 | [Protected data behind a JWT](17-protected-by-jwt.md) | `GET /protected/by-jwt` | Postman |

Do them in order — each one builds on the previous idea:
requests → cookies → sessions → tokens → JWTs → one payload
behind three guards.
