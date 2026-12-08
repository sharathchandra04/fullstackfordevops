# Goal — Fullstack for DevOps

## What this repository is

This repository is a **demo and learning project** that shows, end to end, what a
full-stack developer builds and how a DevOps engineer ships and runs it.

It will grow into a **cluster of microservices**: many web applications, each
running as its own independent service, talking to each other over the network
the way real production systems do. Nothing here is a production product — it
exists so that people who aspire to learn DevOps can open one repository and
see a complete, working example of full-stack development plus the DevOps
practices around it: containers, CI/CD, orchestration, configuration,
observability, and cloud deployment.

If you found this repository and want to understand what it is going to be,
this file is the map. The README covers how to run what exists today; this
file covers where the project is heading and why.

## The overall goal

Build, step by step, a system made of multiple services that communicate with
each other in various formats, implementing everything a full-stack developer
does in a real job:

- **Web applications and APIs** — backends that serve data and frontends that
  consume it.
- **Services talking to services** — synchronous request/response calls,
  asynchronous events, and other communication formats as the project grows.
- **Data** — each service owns its data, with databases, migrations, caching,
  and file storage where they belong.
- **Security basics** — authentication, authorization, input validation, and
  secrets handled through configuration, never hard-coded.
- **Quality** — automated tests for every service, so changes are safe.
- **DevOps delivery** — Docker images for every service, Docker Compose for
  local development, CI/CD pipelines that test and publish images, Kubernetes
  manifests for running the cluster, and infrastructure as code for the
  cloud side.
- **Operations** — health checks, logging, metrics, and scaling, so the
  system behaves like something a team could actually run.

Every piece is added in the open, in small understandable steps, so a learner
can follow the commit history and see *why* each part exists — not just the
finished result.

## First goal: a Flask server

The first concrete goal is to create a **Flask server** (Python) with all the
features a real full-stack backend needs.

## The animal cluster

Every microservice in this cluster is named after an animal — Panda, Cat,
Dog, Giraffe, Hippo, Parrot, and more as the cluster grows. Animal names
make the system memorable: learners remember *which animal does what* far
better than abstract service names.

## Panda — the first microservice

**Panda** (`services/panda/`) is the first service: a Flask server whose
APIs exist so DevOps engineers can execute them and learn how a web server
works — requests and responses, cookies, tokens, and JWTs. APIs are added
**one at a time**, each with tests, a curl example, and a code-flow
explanation. The API roadmap covers, in order:

- Web basics — echo, headers, status codes, delays, health/readiness
- Cookies — expiring vs session vs persistent, random-data cookies,
  request-provided data, a counter cookie updated on every call,
  HttpOnly/Secure/SameSite/Path attributes, signed cookies
- Tokens — opaque bearer tokens: issue, verify, expire, revoke
- JWT — login, decode, expiry, tampering, refresh, cookie vs header, JWKS
- Sessions — server-side state contrasted with JWT
- Caching, CORS, metrics, and failure behavior (flaky endpoints, rate limits)

| # | API | Auth | Status |
|---|---|---|---|
| 1 | `GET /public-api` | none — public | ✅ Implemented |
| 2 | `/echo` (GET/POST/PUT/PATCH/DELETE) | none — public | ✅ Implemented |
| 3 | `GET /cookies/counter` | none — public | ✅ Implemented |
| 4 | `GET /cookies/counter-expiring` | none — public | ✅ Implemented |
| 5 | `GET /cookies/ensure-preference` | none — public | ✅ Implemented |
| 6 | `GET /cookies/action?action=create\|delete` | none — public | ✅ Implemented |
| 7 | `GET /sessions/create?data=<text>` | none — public | ✅ Implemented |
| 8 | `GET /sessions/data` | `session_id` cookie | ✅ Implemented |
| 9 | `GET /tokens/generate` | none — public | ✅ Implemented |
| 10 | `GET /token-sessions/create?data=<text>` | none — public | ✅ Implemented |
| 11 | `GET /token-sessions/data-by-url?token=<token>` | token in URL | ✅ Implemented |
| 12 | `GET /token-sessions/data-by-header` | `Authorization: Bearer` header | ✅ Implemented |
| 13 | `POST /auth/login` | username + password (JSON) | ✅ Implemented |
| 14 | `GET /auth/profile` | `Authorization: Bearer <jwt>` | ✅ Implemented |
| 15 | `GET /protected/by-cookie-session` | `session_id` cookie | ✅ Implemented |
| 16 | `GET /protected/by-uuid-token?token=<token>` | token in URL | ✅ Implemented |
| 17 | `GET /protected/by-jwt` | `Authorization: Bearer <jwt>` | ✅ Implemented |

API #1 answers every caller the same way, with no token and no cookie:

```json
{"message": "Hi, I'm a public API. You can call me without any authentication."}
```

That sameness is the first lesson; protected, cookie, and token APIs come
next, one by one, each contrasting with this one.

API #2, `/echo`, reflects the incoming request back as JSON — method,
query parameters, headers, cookies, body, and client address — so learners
can see exactly what a web server receives.

API #3, `GET /cookies/counter`, teaches how a stateless protocol gains
memory: the server reads the `visits` cookie, adds one, and sets it back
on every call. The cookie is persistent (30-day `Max-Age`), and tampered
values restart the count — cookie data is client-controlled and must be
validated.

API #4, `GET /cookies/counter-expiring`, is the same counter on a
short-lived cookie whose lifetime is drawn at random (60–300 seconds)
on every call: activity re-rolls and refreshes the deadline, inactivity
lets the cookie die — the idle-timeout pattern real sessions use.

API #5, `GET /cookies/ensure-preference`, adds a cookie only
when needed: missing → set it, changed → restore it, correct → send no
`Set-Cookie` at all. The value is hardcoded (`movie_gossip`) — not
configurable by request. Built for browser testing — delete or edit the
cookie in devtools and watch the server put it back.

API #6, `GET /cookies/action?action=create|delete`, creates a
randomly-named cookie or deletes one cookie chosen at random from all
the cookies the client sent — deletion being the same cookie re-sent
with `Max-Age=0`.

APIs #7/#8 are server-side sessions built from scratch. `GET
/sessions/create?data=<text>` stores your data in a plain text file
(`cookie_sessions.txt`, one `session_id,session_data,expiry_time` line per
session) under a random animal session ID (`cat42` — 100 animals ×
numbers 1–100) and returns the ID as a cookie. `GET /sessions/data`
reads the cookie and returns the data; an expired session gets a
`410 Gone`, its cookie deleted, and its line purged. The data never
leaves the server — the cookie carries only the ID.

API #9, `GET /tokens/generate`, generates a random UUID token that
contains nothing — no user, no expiry, no signature, and no stored
copy, so it cannot be verified later. It is the bare-metal starting
point for tokens: opaque randomness, against which stored session
IDs and (later) signed JWTs make sense.

APIs #10–#12 are token sessions: the cookie-session machine with a
UUID token as the session ID, stored in `token_sessions.txt`. The
client carries the token itself and presents it either in the URL
(`GET /token-sessions/data-by-url?token=...`) or in an
`Authorization: Bearer` header (`GET /token-sessions/data-by-header`);
every token failure answers `401` with a status naming the failure,
and expired lines are purged. Storage is what turns API #9's useless
token into a working session.

APIs #13–#14 add login and JWTs. Users live in the pre-populated
`userdatabase.txt` (fictional demo accounts; plain-text passwords
for teaching only, with the warning in the file). `POST /auth/login`
validates credentials and issues a hand-rolled HS256 JWT
(3-minute lifetime); `GET /auth/profile` verifies it from the
`Authorization: Bearer` header and returns the user's fields except
username and password. Unlike token sessions, the JWT verifies
itself — no server storage — at the cost of being unrevocable
before expiry.

APIs #15–#17 put the three credential systems to work on a
single payload: the hardcoded details in `data.txt`. Three
protected APIs return the same data — `GET
/protected/by-cookie-session` (guard: the session_id cookie),
`GET /protected/by-uuid-token` (guard: a stored UUID token,
sent in the URL), and `GET /protected/by-jwt` (guard: a JWT
Bearer token). Every success names its guard in a
`protected_by` field; every call without the right credential
gets a `401 Unauthorized` whose body names the failure and
explains how to get access. The guards are not
interchangeable, and the checks behind them differ — a
session-file lookup, a token-file lookup, and a token that
verifies itself.

Every Panda API has a matching hands-on exercise, in two
versions: `services/panda/exercises/` is the basic,
beginner-friendly set (API explanation, theory, real-world
scenario, the experiment to perform, how to do it with curl,
Postman, and the browser, and which tool is best for that
exercise), and `services/panda/exercises-advanced/` is the
elaborated set for after the basics — deeper real-world
scenarios and "break it and see" check-yourself experiments
with hints.

## How the project will grow

After the Flask server, the repository grows service by service into the
microservices cluster:

1. **Panda, the Flask server** — the first service, built API by API as
   described above.
2. **A frontend web app** — a browser UI that talks to Panda, showing the
   full-stack loop from user click to server and back.
3. **More animals** — additional focused services (Cat, Dog, Giraffe,
   Hippo, Parrot, …), each independently runnable and deployable, each
   named and scoped as it is introduced.
4. **Service-to-service communication in various formats** — starting with
   REST/JSON, then adding asynchronous messaging (queues/events) and other
   formats such as gRPC or WebSockets where they teach something new.
5. **An API gateway** — a single entry point that routes external traffic to
   the right service.
6. **DevOps layers, one at a time** — Docker for every service, Docker
   Compose for the full local cluster, GitHub Actions CI/CD, Kubernetes
   manifests, Helm charts, Terraform for cloud infrastructure, and
   monitoring/logging for the running system.

Each stage stays runnable. A learner should be able to clone the repository
at any point, follow the README, and have the current state of the system
working on their machine.

## Principles

- **Demo first, but built like real work.** Code follows the same structure,
  testing, and configuration discipline as production code — that is what
  makes it worth learning from.
- **Small steps, explained.** Features land one at a time, with documentation
  updated alongside the code.
- **Every service stands on its own.** A service can be run, tested, and
  containerized independently; services integrate through their APIs, never
  by reaching into each other's internals.
- **Readable by beginners.** No environment variables and no hidden
  configuration: every setting is a plain constant in the code, so
  reading the code tells you exactly how the system behaves.
  Environment variables are introduced only when a lesson calls for
  them. Secrets never enter the repository.
- **Free and open tooling.** Everything here runs on free tiers and open
  source tools, so any learner can reproduce it at no cost.

## Who this is for

- People aspiring to learn DevOps who want a realistic full-stack system to
  practice on — containerizing it, pipelining it, deploying it, breaking it,
  and fixing it.
- Full-stack developers who want a reference for how the pieces of a
  microservices system fit together.
- Anyone evaluating the author's full-stack and DevOps skills through working
  code rather than claims.

## Current status

- **Phase 0 — Goal defined.** ✅ This file. The repository starts here so
  its purpose is clear before code lands.
- **Phase 1 — Panda (Flask server).** 🔄 In progress. APIs #1–#14
  (`/public-api`, `/echo`, `/cookies/counter`,
  `/cookies/counter-expiring`, `/cookies/ensure-preference`,
  `/cookies/action`, `/sessions/create`, `/sessions/data`,
  `/tokens/generate`, `/token-sessions/create`,
  `/token-sessions/data-by-url`, `/token-sessions/data-by-header`,
  `/auth/login`, `/auth/profile`) are implemented, tested, and
  pushed; further APIs land one at a time.

---

*Owner: Raja Sharath Chandra Acha ([@sharathchandra04](https://github.com/sharathchandra04)) —
Full Stack Software Engineer | Cloud Architect | AI/ML Engineer | AWS Solutions
Architect Professional.*
