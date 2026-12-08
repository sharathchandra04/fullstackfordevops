# Fullstack for DevOps

A demo microservices project for people learning DevOps: many web
applications running as independent services that talk to each other,
built the way a full-stack developer builds real systems — and shipped
the way a DevOps engineer ships them.

**Start here:** [GOAL.md](GOAL.md) explains what this repository is going
to become, why it exists, and the order it will be built in.

## Where things stand

| Phase | What | Status |
|---|---|---|
| 0 | Goal defined (this README + GOAL.md) | ✅ Done |
| 1 | Panda — Flask server, APIs one at a time (cookies, tokens, JWT…) | 🔄 In progress — APIs #1 `/public-api`, #2 `/echo`, #3 `/cookies/counter`, #4 `/cookies/counter-expiring`, #5 `/cookies/ensure-preference`, #6 `/cookies/action`, #7 `/sessions/create`, #8 `/sessions/data`, #9 `/tokens/generate`, #10 `/token-sessions/create`, #11 `/token-sessions/data-by-url`, #12 `/token-sessions/data-by-header`, #13 `/auth/login`, #14 `/auth/profile`, #15 `/protected/by-cookie-session`, #16 `/protected/by-uuid-token`, #17 `/protected/by-jwt` live, each with a hands-on exercise in `services/panda/exercises/` (basic) and `services/panda/exercises-advanced/` (advanced) |
| 2 | Frontend web app talking to the Flask server | Planned |
| 3 | More services + service-to-service communication (REST, events, more) | Planned |
| 4 | API gateway | Planned |
| 5 | DevOps layers: Docker, Compose, CI/CD, Kubernetes, Terraform, observability | Planned, layered in as services land |

## The idea in one paragraph

Most DevOps tutorials deploy a toy "hello world" app. This repository
builds the kind of system DevOps actually runs in production — multiple
services, each with its own API, data, tests, and container — and then
layers real DevOps practice on top of it. Learners can clone it, run the
cluster locally, and follow each commit to see how a full-stack system
and its delivery pipeline grow together.

## First build: Panda 🐼

Every microservice here is named after an animal. The first is **Panda**
(`services/panda/`), a Python **Flask** server whose APIs teach how a web
server works — cookies, tokens, JWTs — added one at a time, each with
tests and a code-flow explanation.

**Setting up the Panda server:** the full step-by-step guide is
[`services/panda/SETUP.md`](services/panda/SETUP.md) — clone, virtual
environment, install, run, verify, tests, Docker, and troubleshooting.
The short version:

```bash
cd services/panda
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\Activate.ps1
pip install -r requirements.txt
python wsgi.py

curl http://localhost:5000/public-api
# {"message": "Hi, I'm a public API. You can call me without any authentication.", ...}

curl "http://localhost:5000/echo?animal=panda" -H "X-Custom: hello"
# reflects your method, query, headers, cookies, body and client IP back as JSON

curl -c jar.txt -b jar.txt http://localhost:5000/cookies/counter
# counts your visits through a cookie the server updates on every call (1, 2, 3…)
```

See [services/panda/README.md](services/panda/README.md) for the API
table and Docker instructions.

## License

Demo/learning project. Code will be published here as each phase lands.
